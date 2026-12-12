"""CryptoDiversity — Configuration model and JSON loader.

This module defines the data classes that represent a cryptographic
configuration, and a strict JSON loader that rejects structurally
invalid inputs before any semantic validation happens.

`load_config` performs STRUCTURAL checks only:
  - file exists and is valid JSON
  - required keys are present
  - values have the expected types
  - no unknown keys at the top level or component level

Semantic validation (family names, algorithm names, function
matching, duplicate IDs, etc.) is performed by validate_config in
validate.py.

Errors:
  - FileNotFoundError: path does not exist.
  - json.JSONDecodeError: invalid JSON syntax.
  - ConfigFormatError: structurally invalid (missing field, wrong
    type, unknown key, etc.). Contains a list of human-readable
    messages.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple, Union


# ---------------------------------------------------------------------------
# Dataclasses
# ---------------------------------------------------------------------------

@dataclass
class CorrelationInterval:
    """v0.7.0: time-indexed correlation group membership.

    An interval [start, end) is active for any t with start <= t < end.
    Multiple intervals MAY reference the same group_id, provided they
    do not overlap (validation rule E62).
    """
    group_id: str
    start: float          # inclusive
    end: float            # exclusive
    affected: List[str]   # component ids; v0.5.0 group semantics
    note: Optional[str] = None



@dataclass
class ImplementationPath:
    algorithm: str
    implementation: str


@dataclass
class Requirement:
    function: str
    primary: List[str]
    substitutes: List[str] = field(default_factory=list)
    implementation_paths: List["ImplementationPath"] = field(default_factory=list)


@dataclass
class Component:
    id: str
    primary_requirement: str
    primary_family: str
    primary_family_rationale: str
    requirements: List[Requirement]
    implementation: str


@dataclass
class ResourceEntry:
    """v0.6.0: quantum resource estimate for one algorithm."""
    state: str  # estimate_available | no_published_estimate | no_known_attack | unknown
    resource_vector: Optional[Dict[str, int]] = None
    source: Optional[str] = None
    assumption_set: Optional[str] = None
    note: Optional[str] = None


@dataclass
class Configuration:
    id: str
    description: str
    components: List[Component]
    implementation_dependencies: Dict[str, List[str]] = field(default_factory=dict)
    dependency_uncertainty: Dict[str, DependencyUncertaintyEntry] = field(default_factory=dict)
    correlation_groups: Dict[str, List[str]] = field(default_factory=dict)
    quantum_resources: Dict[str, ResourceEntry] = field(default_factory=dict)
    quantum_budget: Dict[str, int] = field(default_factory=dict)
    # v0.7.0: temporal correlation
    temporal_horizon: Optional[Tuple[float, float]] = None  # (t_min, t_max)
    time_unit: Optional[str] = None                          # e.g. "days", "steps"
    correlation_intervals: List[CorrelationInterval] = field(default_factory=list)
    # v0.8.0: migration scheduling
    migration_dependencies: Dict[str, List[str]] = field(default_factory=dict)
    migration_duration: Dict[str, float] = field(default_factory=dict)
    resource_capacity: Dict[str, float] = field(default_factory=dict)
    resource_demand: Dict[str, Dict[str, float]] = field(default_factory=dict)


@dataclass
class ValidationError:
    code: str
    message: str
    location: str


@dataclass
class Scenario:
    """A failure scenario for analysis.

    Both lists are optional. Missing lists are treated as empty.
    """
    failed_implementations: List[str] = field(default_factory=list)
    failed_dependencies: List[str] = field(default_factory=list)


@dataclass
class DependencyUncertaintyEntry:
    """Declared and possible dependencies for one implementation.

    `declared` must match `implementation_dependencies` for the same
    implementation when both are present.
    """
    declared: List[str] = field(default_factory=list)
    possible: List[str] = field(default_factory=list)


# ---------------------------------------------------------------------------
# Exceptions
# ---------------------------------------------------------------------------

class ConfigFormatError(Exception):
    """Raised when a JSON configuration is structurally invalid.

    Attributes:
        messages: list of human-readable error messages, one per
                  detected structural problem.
    """

    def __init__(self, messages: List[str]):
        self.messages = messages
        super().__init__("; ".join(messages))


# ---------------------------------------------------------------------------
# Loader
# ---------------------------------------------------------------------------

_ALLOWED_TOP_KEYS = {"id", "description", "components", "implementation_dependencies", "dependency_uncertainty", "correlation_groups", "quantum_resources", "quantum_budget", "temporal_horizon", "time_unit", "correlation_intervals", "migration_dependencies", "migration_duration", "resource_capacity", "resource_demand"}
_ALLOWED_COMPONENT_KEYS = {
    "id",
    "primary_requirement",
    "primary_family",
    "primary_family_rationale",
    "requirements",
    "implementation",
}
_ALLOWED_REQUIREMENT_KEYS = {"function", "primary", "substitutes", "implementation_paths"}


def _check_keys(obj: Any, allowed: set, path: str, errors: List[str]) -> None:
    if not isinstance(obj, dict):
        errors.append(f"{path}: expected object, got {type(obj).__name__}")
        return
    for k in obj:
        if k not in allowed:
            errors.append(f"{path}: unknown key {k!r}")


def _require(obj: Any, key: str, expected_type: type, path: str,
             errors: List[str]) -> Any:
    if not isinstance(obj, dict):
        return None
    if key not in obj:
        errors.append(f"{path}: missing required key {key!r}")
        return None
    value = obj[key]
    if not isinstance(value, expected_type):
        errors.append(
            f"{path}.{key}: expected {expected_type.__name__}, "
            f"got {type(value).__name__}"
        )
        return None
    return value


def _require_str(obj: Any, key: str, path: str, errors: List[str]) -> Optional[str]:
    return _require(obj, key, str, path, errors)


def _require_list(obj: Any, key: str, path: str, errors: List[str]) -> Optional[list]:
    return _require(obj, key, list, path, errors)


def _parse_implementation_path(raw: Any, path: str, errors: List[str]) -> Optional[ImplementationPath]:
    if not isinstance(raw, dict):
        errors.append(f"{path}: expected object, got {type(raw).__name__}")
        return None
    _check_keys(raw, {"algorithm", "implementation"}, path, errors)
    algorithm = _require_str(raw, "algorithm", path, errors)
    implementation = _require_str(raw, "implementation", path, errors)
    if algorithm is None or implementation is None:
        return None
    return ImplementationPath(algorithm=algorithm, implementation=implementation)


def _parse_requirement(raw: Any, path: str, errors: List[str]) -> Optional[Requirement]:
    _check_keys(raw, _ALLOWED_REQUIREMENT_KEYS, path, errors)
    function = _require_str(raw, "function", path, errors)
    primary = _require_list(raw, "primary", path, errors)
    substitutes = raw.get("substitutes", []) if isinstance(raw, dict) else []
    if not isinstance(substitutes, list):
        errors.append(f"{path}.substitutes: expected list, got {type(substitutes).__name__}")
        substitutes = []
    if primary is not None:
        for i, a in enumerate(primary):
            if not isinstance(a, str):
                errors.append(f"{path}.primary[{i}]: expected str, got {type(a).__name__}")
    for i, a in enumerate(substitutes):
        if not isinstance(a, str):
            errors.append(f"{path}.substitutes[{i}]: expected str, got {type(a).__name__}")

    # Parse implementation_paths (optional, v0.2.0)
    paths_raw = raw.get("implementation_paths", []) if isinstance(raw, dict) else []
    if not isinstance(paths_raw, list):
        errors.append(f"{path}.implementation_paths: expected list, got {type(paths_raw).__name__}")
        paths_raw = []
    implementation_paths: List[ImplementationPath] = []
    for i, p in enumerate(paths_raw):
        parsed = _parse_implementation_path(p, f"{path}.implementation_paths[{i}]", errors)
        if parsed is not None:
            implementation_paths.append(parsed)

    if function is None or primary is None:
        return None
    return Requirement(
        function=function,
        primary=primary,
        substitutes=substitutes,
        implementation_paths=implementation_paths,
    )


def _parse_component(raw: Any, path: str, errors: List[str]) -> Optional[Component]:
    _check_keys(raw, _ALLOWED_COMPONENT_KEYS, path, errors)
    cid = _require_str(raw, "id", path, errors)
    primary_requirement = _require_str(raw, "primary_requirement", path, errors)
    primary_family = _require_str(raw, "primary_family", path, errors)
    rationale = _require_str(raw, "primary_family_rationale", path, errors)
    impl = _require_str(raw, "implementation", path, errors)
    reqs_raw = _require_list(raw, "requirements", path, errors)

    reqs: List[Requirement] = []
    if reqs_raw is not None:
        for i, r in enumerate(reqs_raw):
            parsed = _parse_requirement(r, f"{path}.requirements[{i}]", errors)
            if parsed is not None:
                reqs.append(parsed)

    if None in (cid, primary_requirement, primary_family, rationale, impl):
        return None
    if reqs_raw is None:
        return None
    return Component(
        id=cid,
        primary_requirement=primary_requirement,
        primary_family=primary_family,
        primary_family_rationale=rationale,
        requirements=reqs,
        implementation=impl,
    )


def load_config(path: Union[str, Path]) -> Configuration:
    """Load and structurally parse a JSON configuration.

    Raises:
        FileNotFoundError: if `path` does not exist.
        json.JSONDecodeError: if the file is not valid JSON.
        ConfigFormatError: if the JSON is structurally invalid
            (missing fields, wrong types, unknown keys, etc.).
    """
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"Configuration file not found: {path}")

    with p.open("r", encoding="utf-8") as fh:
        try:
            raw = json.load(fh)
        except json.JSONDecodeError as e:
            # Re-raise as-is (caller distinguishes syntax from structure)
            raise

    errors: List[str] = []
    if not isinstance(raw, dict):
        raise ConfigFormatError([f"top-level: expected object, got {type(raw).__name__}"])

    _check_keys(raw, _ALLOWED_TOP_KEYS, "top-level", errors)

    cid = _require_str(raw, "id", "top-level", errors)
    description = _require_str(raw, "description", "top-level", errors)
    comps_raw = _require_list(raw, "components", "top-level", errors)

    components: List[Component] = []
    if comps_raw is not None:
        if len(comps_raw) == 0:
            errors.append("top-level.components: must not be empty")
        else:
            for i, c in enumerate(comps_raw):
                parsed = _parse_component(c, f"top-level.components[{i}]", errors)
                if parsed is not None:
                    components.append(parsed)

    # Early raise: structural errors before semantic loaders (E61-E64)
    if errors:
        raise ConfigFormatError(errors)

    # At this point types are guaranteed by _require_* checks
    assert cid is not None and description is not None

    # v0.2.0-beta: load implementation_dependencies (optional)
    impl_deps_raw = raw.get("implementation_dependencies", {})
    if not isinstance(impl_deps_raw, dict):
        errors.append("top-level.implementation_dependencies: expected object, "
                      f"got {type(impl_deps_raw).__name__}")
        impl_deps_raw = {}
    implementation_dependencies: Dict[str, List[str]] = {}
    for impl_name, deps in impl_deps_raw.items():
        if not isinstance(impl_name, str):
            errors.append(f"top-level.implementation_dependencies: key must be string, "
                          f"got {type(impl_name).__name__}")
            continue
        if not isinstance(deps, list):
            errors.append(f"top-level.implementation_dependencies[{impl_name!r}]: "
                          f"expected list, got {type(deps).__name__}")
            continue
        valid_deps: List[str] = []
        for j, d in enumerate(deps):
            if not isinstance(d, str):
                errors.append(f"top-level.implementation_dependencies[{impl_name!r}][{j}]: "
                              f"expected str, got {type(d).__name__}")
                continue
            valid_deps.append(d)
        implementation_dependencies[impl_name] = valid_deps

    # v0.3.0: load dependency_uncertainty (optional)
    unc_raw = raw.get("dependency_uncertainty", {})
    if not isinstance(unc_raw, dict):
        errors.append("top-level.dependency_uncertainty: expected object, "
                      f"got {type(unc_raw).__name__}")
        unc_raw = {}
    dependency_uncertainty: Dict[str, DependencyUncertaintyEntry] = {}
    for impl_name, entry in unc_raw.items():
        if not isinstance(impl_name, str):
            errors.append(f"top-level.dependency_uncertainty: key must be string, "
                          f"got {type(impl_name).__name__}")
            continue
        if not isinstance(entry, dict):
            errors.append(f"top-level.dependency_uncertainty[{impl_name!r}]: "
                          f"expected object, got {type(entry).__name__}")
            continue
        declared_raw = entry.get("declared", [])
        possible_raw = entry.get("possible", [])
        if not isinstance(declared_raw, list):
            errors.append(f"top-level.dependency_uncertainty[{impl_name!r}].declared: "
                          f"expected list, got {type(declared_raw).__name__}")
            declared_raw = []
        if not isinstance(possible_raw, list):
            errors.append(f"top-level.dependency_uncertainty[{impl_name!r}].possible: "
                          f"expected list, got {type(possible_raw).__name__}")
            possible_raw = []
        declared: List[str] = []
        for j, d in enumerate(declared_raw):
            if not isinstance(d, str):
                errors.append(f"top-level.dependency_uncertainty[{impl_name!r}].declared[{j}]: "
                              f"expected str, got {type(d).__name__}")
                continue
            declared.append(d)
        possible: List[str] = []
        for j, d in enumerate(possible_raw):
            if not isinstance(d, str):
                errors.append(f"top-level.dependency_uncertainty[{impl_name!r}].possible[{j}]: "
                              f"expected str, got {type(d).__name__}")
                continue
            possible.append(d)
        dependency_uncertainty[impl_name] = DependencyUncertaintyEntry(
            declared=declared,
            possible=possible,
        )

    if errors:
        raise ConfigFormatError(errors)

    # v0.2.0 normalization: inherit component-level implementation
    # into requirements that have no explicit implementation_paths.
    for comp in components:
        for req in comp.requirements:
            if not req.implementation_paths:
                default_paths: List[ImplementationPath] = []
                for alg in list(req.primary) + list(req.substitutes):
                    default_paths.append(
                        ImplementationPath(
                            algorithm=alg,
                            implementation=comp.implementation,
                        )
                    )
                req.implementation_paths = default_paths

    # v0.4.0: load correlation_groups (optional)
    corr_raw = raw.get("correlation_groups", {})
    if not isinstance(corr_raw, dict):
        errors.append("top-level.correlation_groups: expected object, "
                      f"got {type(corr_raw).__name__}")
        corr_raw = {}
    correlation_groups: Dict[str, List[str]] = {}
    for group_name, members in corr_raw.items():
        if not isinstance(group_name, str):
            errors.append("top-level.correlation_groups: key must be string, "
                          f"got {type(group_name).__name__}")
            continue
        if not isinstance(members, list):
            errors.append(f"top-level.correlation_groups[{group_name!r}]: "
                          f"expected list, got {type(members).__name__}")
            continue
        valid_members: List[str] = []
        for j, m in enumerate(members):
            if not isinstance(m, str):
                errors.append(f"top-level.correlation_groups[{group_name!r}][{j}]: "
                              f"expected str, got {type(m).__name__}")
                continue
            valid_members.append(m)
        correlation_groups[group_name] = valid_members

    if errors:
        raise ConfigFormatError(errors)

    # v0.6.0: load quantum_resources (optional)
    qr_raw = raw.get("quantum_resources", {})
    if not isinstance(qr_raw, dict):
        errors.append("top-level.quantum_resources: expected object, "
                      f"got {type(qr_raw).__name__}")
        qr_raw = {}
    quantum_resources: Dict[str, ResourceEntry] = {}
    for alg_name, entry_raw in qr_raw.items():
        if not isinstance(alg_name, str):
            errors.append("top-level.quantum_resources: key must be string, "
                          f"got {type(alg_name).__name__}")
            continue
        if not isinstance(entry_raw, dict):
            errors.append(f"top-level.quantum_resources[{alg_name!r}]: "
                          f"expected object, got {type(entry_raw).__name__}")
            continue
        state = entry_raw.get("state")
        if state not in ("estimate_available", "no_published_estimate",
                         "no_known_attack", "unknown"):
            errors.append(f"top-level.quantum_resources[{alg_name!r}].state: "
                          f"invalid state {state!r}")
            continue
        vector_raw = entry_raw.get("resource_vector")
        resource_vector = None
        if vector_raw is not None:
            if not isinstance(vector_raw, dict):
                errors.append(f"top-level.quantum_resources[{alg_name!r}].resource_vector: "
                              f"expected object, got {type(vector_raw).__name__}")
                continue
            resource_vector = {}
            for dim, val in vector_raw.items():
                if not isinstance(dim, str):
                    errors.append(f"top-level.quantum_resources[{alg_name!r}].resource_vector: "
                                  f"key must be string, got {type(dim).__name__}")
                    continue
                if not isinstance(val, int) or val < 0:
                    errors.append(f"top-level.quantum_resources[{alg_name!r}].resource_vector[{dim!r}]: "
                                  f"expected non-negative int, got {val!r}")
                    continue
                resource_vector[dim] = val
        quantum_resources[alg_name] = ResourceEntry(
            state=state,
            resource_vector=resource_vector,
            source=entry_raw.get("source"),
            assumption_set=entry_raw.get("assumption_set"),
            note=entry_raw.get("note"),
        )

    # v0.6.0: load quantum_budget (optional)
    budget_raw = raw.get("quantum_budget", {})
    if not isinstance(budget_raw, dict):
        errors.append("top-level.quantum_budget: expected object, "
                      f"got {type(budget_raw).__name__}")
        budget_raw = {}
    quantum_budget: Dict[str, int] = {}
    for dim, val in budget_raw.items():
        if not isinstance(dim, str):
            errors.append("top-level.quantum_budget: key must be string, "
                          f"got {type(dim).__name__}")
            continue
        if not isinstance(val, int) or val < 0:
            errors.append(f"top-level.quantum_budget[{dim!r}]: "
                          f"expected non-negative int, got {val!r}")
            continue
        quantum_budget[dim] = val

    # v0.7.0: temporal correlation (optional)
    temporal_horizon = None
    time_unit = None
    correlation_intervals = []

    horizon_raw = raw.get("temporal_horizon")
    if horizon_raw is not None:
        if not isinstance(horizon_raw, (list, tuple)) or len(horizon_raw) != 2:
            errors.append("top-level.temporal_horizon: expected [t_min, t_max]")
        else:
            t_min, t_max = horizon_raw
            if not isinstance(t_min, (int, float)) or not isinstance(t_max, (int, float)):
                errors.append("top-level.temporal_horizon: both values must be numbers")
            elif t_min >= t_max:
                errors.append(
                    f"top-level.temporal_horizon: t_min ({t_min}) must be < t_max ({t_max}) (E60)"
                )
            else:
                temporal_horizon = (float(t_min), float(t_max))

    tu_raw = raw.get("time_unit")
    if tu_raw is not None:
        if not isinstance(tu_raw, str):
            errors.append("top-level.time_unit: expected string")
        else:
            time_unit = tu_raw

    intervals_raw = raw.get("correlation_intervals", [])
    if not isinstance(intervals_raw, list):
        errors.append("top-level.correlation_intervals: expected list")
        intervals_raw = []

    for idx, iv_raw in enumerate(intervals_raw):
        if not isinstance(iv_raw, dict):
            errors.append(f"correlation_intervals[{idx}]: expected object")
            continue
        gid = iv_raw.get("group_id")
        start = iv_raw.get("start")
        end = iv_raw.get("end")
        affected = iv_raw.get("affected")
        note = iv_raw.get("note")

        ok = True
        if not isinstance(gid, str) or not gid:
            errors.append(f"correlation_intervals[{idx}].group_id: expected non-empty string")
            ok = False
        if not isinstance(start, (int, float)) or not isinstance(end, (int, float)):
            errors.append(f"correlation_intervals[{idx}]: start/end must be numbers")
            ok = False
        elif start == end:
            errors.append(f"correlation_intervals[{idx}]: start == end (E61)")
            ok = False
        elif start > end:
            errors.append(f"correlation_intervals[{idx}]: start > end")
            ok = False
        if not isinstance(affected, list) or not affected:
            errors.append(f"correlation_intervals[{idx}].affected: expected non-empty list")
            ok = False
        else:
            for cid in affected:
                if not isinstance(cid, str):
                    errors.append(f"correlation_intervals[{idx}].affected: entries must be strings")
                    ok = False
                    break

        if ok:
            correlation_intervals.append(CorrelationInterval(
                group_id=gid,
                start=float(start),
                end=float(end),
                affected=list(affected),
                note=note,
            ))

    # E62: overlap within same group_id
    from collections import defaultdict
    by_group = defaultdict(list)
    for iv in correlation_intervals:
        by_group[iv.group_id].append(iv)
    for gid, ivs in by_group.items():
        sorted_ivs = sorted(ivs, key=lambda x: x.start)
        for i in range(len(sorted_ivs) - 1):
            a, b = sorted_ivs[i], sorted_ivs[i + 1]
            if a.end > b.start:
                errors.append(
                    f"correlation_intervals: overlapping intervals for group_id {gid!r} "
                    f"([{a.start},{a.end}) and [{b.start},{b.end})) (E62)"
                )

    # E64: intervals without horizon
    if correlation_intervals and temporal_horizon is None:
        errors.append(
            "top-level: correlation_intervals present but temporal_horizon missing (E64)"
        )

    # v0.8.0: load migration scheduling inputs (optional)
    migration_dependencies: Dict[str, List[str]] = {}
    md_raw = raw.get("migration_dependencies", {})
    if isinstance(md_raw, dict):
        for cid, deps in md_raw.items():
            if not isinstance(cid, str):
                errors.append("top-level.migration_dependencies: key must be string")
                continue
            if not isinstance(deps, list):
                errors.append(f"top-level.migration_dependencies[{cid!r}]: expected list")
                continue
            clean = [d for d in deps if isinstance(d, str)]
            if len(clean) != len(deps):
                errors.append(f"top-level.migration_dependencies[{cid!r}]: entries must be strings")
            migration_dependencies[cid] = clean
    elif md_raw:
        errors.append("top-level.migration_dependencies: expected object")

    migration_duration: Dict[str, float] = {}
    dur_raw = raw.get("migration_duration", {})
    if isinstance(dur_raw, dict):
        for cid, val in dur_raw.items():
            if not isinstance(cid, str):
                errors.append("top-level.migration_duration: key must be string")
                continue
            if not isinstance(val, (int, float)):
                errors.append(f"top-level.migration_duration[{cid!r}]: expected number")
                continue
            migration_duration[cid] = float(val)
    elif dur_raw:
        errors.append("top-level.migration_duration: expected object")

    resource_capacity: Dict[str, float] = {}
    cap_raw = raw.get("resource_capacity", {})
    if isinstance(cap_raw, dict):
        for r, val in cap_raw.items():
            if not isinstance(r, str):
                errors.append("top-level.resource_capacity: key must be string")
                continue
            if not isinstance(val, (int, float)) or val < 0:
                errors.append(f"top-level.resource_capacity[{r!r}]: expected non-negative number")
                continue
            resource_capacity[r] = float(val)
    elif cap_raw:
        errors.append("top-level.resource_capacity: expected object")

    resource_demand: Dict[str, Dict[str, float]] = {}
    dem_raw = raw.get("resource_demand", {})
    if isinstance(dem_raw, dict):
        for cid, demands in dem_raw.items():
            if not isinstance(cid, str):
                errors.append("top-level.resource_demand: key must be string")
                continue
            if not isinstance(demands, dict):
                errors.append(f"top-level.resource_demand[{cid!r}]: expected object")
                continue
            clean = {}
            for r, val in demands.items():
                if not isinstance(r, str):
                    errors.append(f"top-level.resource_demand[{cid!r}]: key must be string")
                    continue
                if not isinstance(val, (int, float)) or val < 0:
                    errors.append(f"top-level.resource_demand[{cid!r}][{r!r}]: expected non-negative number")
                    continue
                clean[r] = float(val)
            resource_demand[cid] = clean
    elif dem_raw:
        errors.append("top-level.resource_demand: expected object")

    if errors:
        raise ConfigFormatError(errors)

    return Configuration(
        id=cid,
        description=description,
        components=components,
        implementation_dependencies=implementation_dependencies,
        dependency_uncertainty=dependency_uncertainty,
        correlation_groups=correlation_groups,
        quantum_resources=quantum_resources,
        quantum_budget=quantum_budget,
        temporal_horizon=temporal_horizon,
        time_unit=time_unit,
        correlation_intervals=correlation_intervals,
        migration_dependencies=migration_dependencies,
        migration_duration=migration_duration,
        resource_capacity=resource_capacity,
        resource_demand=resource_demand,
    )
