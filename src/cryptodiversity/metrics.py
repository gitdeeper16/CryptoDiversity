"""CryptoDiversity — Metric computations.

Implements:
  - Primary-Family Concentration (HHI)
  - Family Failure Impact
  - Capability under family failure (Capable(c, f))
  - Implementation Exposure
  - Implementation Impact (v0.1.0: whole_library scope only)

All functions assume a VALID configuration (caller must call
validate_config first). Behavior on invalid configs is undefined.

Formulas:
  p_f = |{c : primary_family(c) = f}| / N
  HHI = sum_f p_f^2

  Capable(c, f) = for all r in requirements(c):
                    exists a in primary(r) + substitutes(r):
                      family(a) != f

  Impact(f) = |{c : not Capable(c, f)}| / N

  Exposure(i) = |{c : implementation(c) = i}| / N
  ImplImpact(i, whole_library) = |{c : implementation(c) = i}| / N
  (equal to Exposure in v0.1.0 due to no-alternative-impl assumption)
"""

from __future__ import annotations

from typing import Dict, List

from .config import Component, Configuration, ImplementationPath, Scenario
from .taxonomy import ALGORITHMS, FAMILIES


# ---------------------------------------------------------------------------
# HHI
# ---------------------------------------------------------------------------

def compute_hhi(config: Configuration) -> float:
    """Primary-Family Concentration (HHI)."""
    n = len(config.components)
    if n == 0:
        return 0.0

    family_counts: Dict[str, int] = {}
    for c in config.components:
        family_counts[c.primary_family] = family_counts.get(c.primary_family, 0) + 1

    hhi = 0.0
    for count in family_counts.values():
        share = count / n
        hhi += share * share
    return hhi


# ---------------------------------------------------------------------------
# Capability and Impact
# ---------------------------------------------------------------------------

def _algorithm_family(name: str) -> str | None:
    alg = ALGORITHMS.get(name)
    return alg.family if alg else None


def component_is_capable_under(component: Component, family: str) -> bool:
    """Return Capable(c, f) for a single component."""
    for r in component.requirements:
        # Paths(r) = primary + substitutes
        paths = list(r.primary) + list(r.substitutes)
        # Capable iff at least one path is outside the failed family
        outside = False
        for a in paths:
            fam = _algorithm_family(a)
            if fam is not None and fam != family:
                outside = True
                break
        if not outside:
            return False
    return True


def compute_impact(config: Configuration, family: str) -> Dict:
    """Family Failure Impact for one family."""
    n = len(config.components)
    if n == 0:
        return {
            "family": family,
            "impact": 0.0,
            "incapable_components": [],
        }

    incapable: List[str] = []
    for c in config.components:
        if not component_is_capable_under(c, family):
            incapable.append(c.id)

    return {
        "family": family,
        "impact": len(incapable) / n,
        "incapable_components": incapable,
    }


def compute_all_impacts(config: Configuration) -> Dict[str, Dict]:
    """Impact for every family present in the config."""
    families_present = {c.primary_family for c in config.components}
    return {f: compute_impact(config, f) for f in sorted(families_present)}


def compute_capable_under(config: Configuration) -> Dict[str, Dict[str, bool]]:
    """Return {component_id: {family: capable?}} for all components
    and all families present in the config."""
    families_present = sorted({c.primary_family for c in config.components})
    result: Dict[str, Dict[str, bool]] = {}
    for c in config.components:
        result[c.id] = {
            f: component_is_capable_under(c, f)
            for f in families_present
        }
    return result


# ---------------------------------------------------------------------------
# Type B: Implementation Exposure and Impact
# ---------------------------------------------------------------------------

ALLOWED_SCOPES = frozenset({"whole_library"})


def compute_impl_exposure(config: Configuration, implementation: str) -> Dict:
    """Structural exposure of a single implementation."""
    n = len(config.components)
    if n == 0:
        return {
            "implementation": implementation,
            "exposure": 0.0,
            "dependent_components": [],
        }

    dependent = [c.id for c in config.components if c.implementation == implementation]
    return {
        "implementation": implementation,
        "exposure": len(dependent) / n,
        "dependent_components": dependent,
    }


def component_is_capable_under_impl(component: Component, implementation: str) -> bool:
    """Return Capable_B(c, i) for a single component under v0.2.0 rules.

    A component is capable under failure of implementation i iff, for
    every requirement r, there exists at least one valid implementation
    path whose implementation is not i.
    """
    for r in component.requirements:
        paths = r.implementation_paths
        if not paths:
            return False
        outside = any(p.implementation != implementation for p in paths)
        if not outside:
            return False
    return True


def compute_impl_impact(
    config: Configuration,
    implementation: str,
    scope: str = "whole_library",
) -> Dict:
    """Path-aware impact of implementation failure (v0.2.0).

    v0.2.0: only scope='whole_library' is supported.
    A component is incapable under failure of i iff every requirement
    has no path outside i.
    """
    if scope not in ALLOWED_SCOPES:
        raise ValueError(
            f"scope not supported in v0.2.0: {scope!r}; "
            f"allowed: {sorted(ALLOWED_SCOPES)}"
        )
    n = len(config.components)
    if n == 0:
        return {
            "implementation": implementation,
            "scope": scope,
            "impact": 0.0,
            "incapable_components": [],
        }
    incapable = [
        c.id for c in config.components
        if not component_is_capable_under_impl(c, implementation)
    ]
    return {
        "implementation": implementation,
        "scope": scope,
        "impact": len(incapable) / n,
        "incapable_components": incapable,
    }


def compute_impl_resilience(
    config: Configuration,
    implementation: str,
    scope: str = "whole_library",
) -> Dict:
    """Implementation Resilience R(i) = 1 - Impact_B(i)."""
    impact_dict = compute_impl_impact(config, implementation, scope)
    return {
        "implementation": implementation,
        "scope": scope,
        "resilience": 1.0 - impact_dict["impact"],
    }


def compute_all_impl_exposures(config: Configuration) -> Dict[str, Dict]:
    """Exposure for every distinct implementation in the config."""
    impls = sorted({c.implementation for c in config.components})
    return {i: compute_impl_exposure(config, i) for i in impls}


def compute_all_impl_impacts(
    config: Configuration,
    scope: str = "whole_library",
) -> List[Dict]:
    """Impact for every distinct implementation under the given scope."""
    impls = sorted({c.implementation for c in config.components})
    return [compute_impl_impact(config, i, scope) for i in impls]


def compute_all_impl_resiliences(
    config: Configuration,
    scope: str = "whole_library",
) -> List[Dict]:
    """Resilience for every distinct implementation under the given scope."""
    impls = sorted({c.implementation for c in config.components})
    return [compute_impl_resilience(config, i, scope) for i in impls]


# ---------------------------------------------------------------------------
# v0.2.0-beta: Dependency-Aware Resilience
# ---------------------------------------------------------------------------


def _dependencies_of(config: Configuration, implementation: str) -> set:
    """Return the declared dependency set for an implementation."""
    return set(config.implementation_dependencies.get(implementation, []))


def affected_implementations(
    config: Configuration,
    scenario: Scenario,
) -> set:
    """Return the set of implementation labels affected by a scenario.

    Affected(i, d) :=
        [ i in d.failed_implementations ]
        OR
        [ Dependencies(i) intersect d.failed_dependencies is non-empty ]
    """
    failed_impls = set(scenario.failed_implementations)
    failed_deps = set(scenario.failed_dependencies)

    # Collect all implementations used anywhere (component-level and paths)
    all_impls: set = set()
    for c in config.components:
        all_impls.add(c.implementation)
        for r in c.requirements:
            for path in r.implementation_paths:
                all_impls.add(path.implementation)

    affected: set = set()
    for impl in all_impls:
        if impl in failed_impls:
            affected.add(impl)
        elif _dependencies_of(config, impl) & failed_deps:
            affected.add(impl)
    return affected


def is_path_available(
    config: Configuration,
    scenario: Scenario,
    path: ImplementationPath,
) -> bool:
    """Available(p, d) := not Affected(Implementation(p), d)."""
    affected = affected_implementations(config, scenario)
    return path.implementation not in affected


def component_is_capable_under_scenario(
    config: Configuration,
    scenario: Scenario,
    component: Component,
) -> bool:
    """Capable_B+(c, d) := AND over requirements of a non-affected path."""
    affected = affected_implementations(config, scenario)
    for r in component.requirements:
        available = any(
            p.implementation not in affected
            for p in r.implementation_paths
        )
        if not available:
            return False
    return True


def compute_impact_scenario(
    config: Configuration,
    scenario: Scenario,
) -> Dict:
    """Impact_B+(d) := fraction of components that lose capability."""
    n = len(config.components)
    if n == 0:
        return {
            "scenario": scenario,
            "impact": 0.0,
            "incapable_components": [],
        }

    incapable = [
        c.id for c in config.components
        if not component_is_capable_under_scenario(config, scenario, c)
    ]
    return {
        "scenario": scenario,
        "impact": len(incapable) / n,
        "incapable_components": incapable,
    }


def compute_impact_alpha_as_scenario(
    config: Configuration,
    implementation: str,
) -> Dict:
    """Regression helper: Impact_B+(d) with only `implementation` named.

    This must equal Impact_B(implementation). It is used in tests and
    in the regression harness.
    """
    scenario = Scenario(
        failed_implementations=[implementation],
        failed_dependencies=[],
    )
    return compute_impact_scenario(config, scenario)


# ---------------------------------------------------------------------------
# v0.3.0: Dependency Uncertainty — bounds
# ---------------------------------------------------------------------------


def _dependencies_min(config: Configuration, implementation: str) -> set:
    """Declared dependencies only (lower-bound knowledge)."""
    return set(config.implementation_dependencies.get(implementation, []))


def _dependencies_max(config: Configuration, implementation: str) -> set:
    """Declared plus possible dependencies (upper-bound knowledge)."""
    declared = _dependencies_min(config, implementation)
    entry = config.dependency_uncertainty.get(implementation)
    if entry is None:
        return declared
    return declared | set(entry.possible)


def _affected_for_dependencies(
    config: Configuration,
    scenario: Scenario,
    deps_fn,
) -> set:
    """Generic affected set, parameterized by the dependency lookup.

    `deps_fn(config, impl) -> set` returns the dependency set to use
    (min = declared only; max = declared + possible).
    """
    failed_impls = set(scenario.failed_implementations)
    failed_deps = set(scenario.failed_dependencies)

    all_impls: set = set()
    for c in config.components:
        all_impls.add(c.implementation)
        for r in c.requirements:
            for path in r.implementation_paths:
                all_impls.add(path.implementation)

    affected: set = set()
    for impl in all_impls:
        if impl in failed_impls:
            affected.add(impl)
        elif deps_fn(config, impl) & failed_deps:
            affected.add(impl)
    return affected


def affected_implementations_min(config: Configuration, scenario: Scenario) -> set:
    """Affected implementations under declared-only knowledge."""
    return _affected_for_dependencies(config, scenario, _dependencies_min)


def affected_implementations_max(config: Configuration, scenario: Scenario) -> set:
    """Affected implementations under declared-plus-possible knowledge."""
    return _affected_for_dependencies(config, scenario, _dependencies_max)


def _component_capable_under_affected(
    component: Component,
    affected: set,
) -> bool:
    """AND over requirements of an available path outside `affected`."""
    for r in component.requirements:
        available = any(
            p.implementation not in affected
            for p in r.implementation_paths
        )
        if not available:
            return False
    return True


def compute_impact_min(config: Configuration, scenario: Scenario) -> Dict:
    """Impact under declared-only knowledge (lower bound)."""
    n = len(config.components)
    if n == 0:
        return {
            "scenario": scenario,
            "impact_min": 0.0,
            "incapable_components": [],
        }

    affected = affected_implementations_min(config, scenario)
    incapable = [
        c.id for c in config.components
        if not _component_capable_under_affected(c, affected)
    ]
    return {
        "scenario": scenario,
        "impact_min": len(incapable) / n,
        "incapable_components": incapable,
    }


def compute_impact_max(config: Configuration, scenario: Scenario) -> Dict:
    """Impact under declared-plus-possible knowledge (upper bound)."""
    n = len(config.components)
    if n == 0:
        return {
            "scenario": scenario,
            "impact_max": 0.0,
            "incapable_components": [],
        }

    affected = affected_implementations_max(config, scenario)
    incapable = [
        c.id for c in config.components
        if not _component_capable_under_affected(c, affected)
    ]
    return {
        "scenario": scenario,
        "impact_max": len(incapable) / n,
        "incapable_components": incapable,
    }


def compute_uncertainty_bounds(config: Configuration, scenario: Scenario) -> Dict:
    """Compute both bounds and return them together.

    Returns:
        {
            "scenario": scenario,
            "impact_min": float,
            "impact_max": float,
            "incapable_min": list[str],
            "incapable_max": list[str],
        }
    """
    lo = compute_impact_min(config, scenario)
    hi = compute_impact_max(config, scenario)
    return {
        "scenario": scenario,
        "impact_min": lo["impact_min"],
        "impact_max": hi["impact_max"],
        "incapable_min": lo["incapable_components"],
        "incapable_max": hi["incapable_components"],
    }


# ---------------------------------------------------------------------------
# v0.4.0: Dependency Correlation
# ---------------------------------------------------------------------------

def _compute_impact_for_failed_deps(
    config: Configuration,
    failed_deps: set,
) -> Dict:
    """Compute impact when the given set of dependencies fails.

    A component is incapable if, for at least one requirement, all
    implementation paths point to affected implementations. A path is
    affected if its implementation is in `implementation_dependencies`
    and that implementation depends on at least one of `failed_deps`.
    """
    n = len(config.components)
    if n == 0:
        return {"impact": 0.0, "incapable_components": []}

    # Build: implementation -> set of deps
    impl_deps: Dict[str, set] = {}
    for impl, deps in config.implementation_dependencies.items():
        impl_deps[impl] = set(deps)

    # Affected implementations: depend on at least one failed dep
    affected_impls: set = set()
    for impl, deps in impl_deps.items():
        if deps & failed_deps:
            affected_impls.add(impl)

    # Also, v0.3.0 possible deps: if a failed dep is only possible (not declared)
    # we treat it as an upper-bound scenario. For v0.4.0, we only use declared.
    # (min is not used; correlation is a single definite scenario.)

    incapable = []
    for c in config.components:
        capable = True
        for r in c.requirements:
            if not r.implementation_paths:
                # No paths: fall back to component-level implementation
                if c.implementation in affected_impls:
                    capable = False
                    break
                continue
            # Capable if at least one path is not affected
            path_ok = any(
                p.implementation not in affected_impls
                for p in r.implementation_paths
            )
            if not path_ok:
                capable = False
                break
        if not capable:
            incapable.append(c.id)

    return {
        "impact": len(incapable) / n,
        "incapable_components": incapable,
    }


def compute_impact_corr(config: Configuration, group_name: str) -> Dict:
    """v0.4.0: impact of one correlation group failing as a unit.

    All dependencies in `group_name` fail simultaneously.
    """
    if group_name not in config.correlation_groups:
        raise KeyError(f"Unknown correlation group: {group_name!r}")
    failed = set(config.correlation_groups[group_name])
    result = _compute_impact_for_failed_deps(config, failed)
    return {
        "group": group_name,
        "failed_dependencies": sorted(failed),
        "impact": result["impact"],
        "incapable_components": result["incapable_components"],
    }


def compute_impact_corr_all(config: Configuration) -> Dict:
    """v0.4.0: per-group, max individual, and combined impact.

    Returns:
        {
            "per_group": {group_name: {...}},
            "max_impact": float,
            "max_group": str | None,
            "combined_impact": float,
            "combined_incapable": list[str],
            "num_groups": int,
        }
    """
    groups = config.correlation_groups
    if not groups:
        return {
            "per_group": {},
            "max_impact": 0.0,
            "max_group": None,
            "combined_impact": 0.0,
            "combined_incapable": [],
            "num_groups": 0,
        }

    per_group: Dict[str, Dict] = {}
    for g in groups:
        per_group[g] = compute_impact_corr(config, g)

    # Max individual
    max_impact = 0.0
    max_group = None
    for g, r in per_group.items():
        if r["impact"] > max_impact:
            max_impact = r["impact"]
            max_group = g

    # Combined: all groups fail simultaneously
    all_failed: set = set()
    for members in groups.values():
        all_failed.update(members)
    combined = _compute_impact_for_failed_deps(config, all_failed)

    return {
        "per_group": per_group,
        "max_impact": max_impact,
        "max_group": max_group,
        "combined_impact": combined["impact"],
        "combined_incapable": combined["incapable_components"],
        "num_groups": len(groups),
    }


# ---------------------------------------------------------------------------
# v0.6.0: Quantum Resource Exposure
# ---------------------------------------------------------------------------

def _component_algorithm(component: Component) -> str | None:
    """Return the primary algorithm of a component, or None if unclear."""
    # Use the first requirement's first primary algorithm as the canonical
    # algorithm for the component. This is the same convention used by
    # compute_hhi (primary_family) and compute_impact (family).
    if not component.requirements:
        return None
    r = component.requirements[0]
    if not r.primary:
        return None
    return r.primary[0]


def _compare_vector(
    estimate: Dict[str, int],
    budget: Dict[str, int],
) -> tuple[str, Optional[str]]:
    """Compare an estimate vector to a budget vector.

    Returns (outcome, reason):
      outcome ∈ {within_budget, exceeds_budget, not_comparable}
      reason: None if comparable, else a short string explaining why not.
    """
    # Dimensions present in BOTH are compared.
    # Dimensions present in only one are ignored.
    common = set(estimate.keys()) & set(budget.keys())
    if not common:
        return "not_comparable", "no common dimensions"
    for dim in common:
        if estimate[dim] > budget[dim]:
            return "exceeds_budget", f"{dim}: {estimate[dim]} > {budget[dim]}"
    return "within_budget", None


def compute_quantum_exposure(config: Configuration) -> Dict:
    """v0.6.0: compute Quantum_Resource_Exposure and Coverage.

    Uses config.quantum_resources (estimates per algorithm) and
    config.quantum_budget (analyst-declared budget vector).

    Returns a dict with:
      budget, n_components, n_comparable, n_within, n_exceeds,
      n_not_comparable, exposure, coverage, per_component, per_family.
    """
    budget = config.quantum_budget or {}
    n = len(config.components)
    if n == 0:
        return {
            "budget": budget,
            "n_components": 0,
            "n_comparable": 0,
            "n_within": 0,
            "n_exceeds": 0,
            "n_not_comparable": 0,
            "exposure": "not_evaluable",
            "coverage": 0.0,
            "per_component": [],
            "per_family": {},
        }

    if not budget:
        # No budget declared: every component is not_comparable
        per_component = [
            {
                "component_id": c.id,
                "algorithm": _component_algorithm(c),
                "outcome": "not_comparable",
                "reason": "no budget declared",
            }
            for c in config.components
        ]
        return {
            "budget": {},
            "n_components": n,
            "n_comparable": 0,
            "n_within": 0,
            "n_exceeds": 0,
            "n_not_comparable": n,
            "exposure": "not_evaluable",
            "coverage": 0.0,
            "per_component": per_component,
            "per_family": {},
        }

    per_component = []
    n_comparable = 0
    n_within = 0
    n_exceeds = 0
    n_not_comparable = 0
    per_family_counts: Dict[str, Dict[str, int]] = {}

    for c in config.components:
        alg = _component_algorithm(c)
        family = c.primary_family
        entry = config.quantum_resources.get(alg) if alg else None

        if alg is None:
            outcome, reason = "not_comparable", "no algorithm"
        elif entry is None:
            outcome, reason = "not_comparable", f"no quantum_resources entry for {alg!r}"
        elif entry.state != "estimate_available":
            outcome, reason = "not_comparable", f"state={entry.state}"
        elif not entry.resource_vector:
            outcome, reason = "not_comparable", "empty resource_vector"
        else:
            outcome, reason = _compare_vector(entry.resource_vector, budget)

        if outcome == "within_budget":
            n_comparable += 1
            n_within += 1
        elif outcome == "exceeds_budget":
            n_comparable += 1
            n_exceeds += 1
        else:
            n_not_comparable += 1

        if family not in per_family_counts:
            per_family_counts[family] = {
                "n_components": 0,
                "n_comparable": 0,
                "n_within": 0,
                "n_exceeds": 0,
                "n_not_comparable": 0,
            }
        fc = per_family_counts[family]
        fc["n_components"] += 1
        if outcome == "within_budget":
            fc["n_comparable"] += 1
            fc["n_within"] += 1
        elif outcome == "exceeds_budget":
            fc["n_comparable"] += 1
            fc["n_exceeds"] += 1
        else:
            fc["n_not_comparable"] += 1

        per_component.append(
            {
                "component_id": c.id,
                "algorithm": alg,
                "outcome": outcome,
                "reason": reason,
            }
        )

    if n_comparable > 0:
        exposure_value = n_within / n_comparable
    else:
        exposure_value = "not_evaluable"

    per_family = {}
    for fam, fc in per_family_counts.items():
        if fc["n_comparable"] > 0:
            per_family[fam] = {
                **fc,
                "exposure": fc["n_within"] / fc["n_comparable"],
                "coverage": fc["n_comparable"] / fc["n_components"],
            }
        else:
            per_family[fam] = {
                **fc,
                "exposure": "not_evaluable",
                "coverage": 0.0,
            }

    return {
        "budget": budget,
        "n_components": n,
        "n_comparable": n_comparable,
        "n_within": n_within,
        "n_exceeds": n_exceeds,
        "n_not_comparable": n_not_comparable,
        "exposure": exposure_value,
        "coverage": n_comparable / n,
        "per_component": per_component,
        "per_family": per_family,
    }
