"""CryptoDiversity — Semantic validation of configurations.

`validate_config` returns a list of ValidationError. Empty list means
the configuration is semantically valid. Any non-empty list means the
tool MUST NOT compute metrics.

Structural validation is done in load_config (config.py). This module
assumes a structurally valid Configuration object.
"""

from __future__ import annotations

from typing import List

from .config import Component, Configuration, Requirement, ValidationError
from .taxonomy import (
    ALGORITHMS,
    FAMILIES,
    algorithm_serves_function,
    is_known_algorithm,
    is_known_family,
)


ALLOWED_FUNCTIONS = frozenset({"kem", "sig"})


def validate_config(config: Configuration) -> List[ValidationError]:
    """Return all semantic validation errors. Empty list = valid."""
    errors: List[ValidationError] = []

    # --- Top-level checks ---
    if not config.id:
        errors.append(ValidationError(
            code="EMPTY_CONFIG_ID",
            message="Configuration id must not be empty",
            location="top-level.id",
        ))
    if not config.description:
        errors.append(ValidationError(
            code="EMPTY_DESCRIPTION",
            message="Configuration description must not be empty",
            location="top-level.description",
        ))
    if not config.components:
        errors.append(ValidationError(
            code="EMPTY_COMPONENTS",
            message="Configuration must have at least one component",
            location="top-level.components",
        ))
        return errors  # no point checking further

    # --- v0.2.0-beta: implementation dependencies ---
    _validate_implementation_dependencies(config, errors)

    # --- v0.3.0: dependency uncertainty ---
    _validate_dependency_uncertainty(config, errors)
    _validate_correlation_groups(config, errors)
    _validate_quantum_resources(config, errors)

    # --- Duplicate component IDs ---
    seen_ids = {}
    for i, c in enumerate(config.components):
        if c.id in seen_ids:
            errors.append(ValidationError(
                code="DUPLICATE_COMPONENT_ID",
                message=f"Duplicate component id {c.id!r} "
                        f"(first at index {seen_ids[c.id]}, again at {i})",
                location=f"components[{i}].id",
            ))
        else:
            seen_ids[c.id] = i

    # --- Per-component checks ---
    for i, c in enumerate(config.components):
        _validate_component(c, i, errors)

    return errors


def _validate_component(
    c: Component,
    index: int,
    errors: List[ValidationError],
) -> None:
    loc = f"components[{index}]"

    # Required string fields
    if not c.primary_family:
        errors.append(ValidationError(
            code="PRIMARY_FAMILY_MISSING",
            message="primary_family must not be empty",
            location=f"{loc}.primary_family",
        ))
    elif not is_known_family(c.primary_family):
        errors.append(ValidationError(
            code="UNKNOWN_FAMILY",
            message=f"Unknown family {c.primary_family!r}; "
                    f"known families: {sorted(FAMILIES.keys())}",
            location=f"{loc}.primary_family",
        ))

    if not c.primary_requirement:
        errors.append(ValidationError(
            code="PRIMARY_REQUIREMENT_MISSING",
            message="primary_requirement must not be empty",
            location=f"{loc}.primary_requirement",
        ))

    if not c.primary_family_rationale:
        errors.append(ValidationError(
            code="RATIONALE_MISSING",
            message="primary_family_rationale must not be empty",
            location=f"{loc}.primary_family_rationale",
        ))

    if not c.implementation:
        errors.append(ValidationError(
            code="IMPLEMENTATION_MISSING",
            message="implementation must not be empty",
            location=f"{loc}.implementation",
        ))

    if not c.requirements:
        errors.append(ValidationError(
            code="EMPTY_REQUIREMENTS",
            message="Component must have at least one requirement",
            location=f"{loc}.requirements",
        ))
        return

    # Duplicate functions
    seen_functions = set()
    for j, r in enumerate(c.requirements):
        if r.function in seen_functions:
            errors.append(ValidationError(
                code="DUPLICATE_REQUIREMENT",
                message=f"Duplicate requirement function {r.function!r}",
                location=f"{loc}.requirements[{j}].function",
            ))
        seen_functions.add(r.function)

    # primary_requirement must be among requirements
    req_functions = {r.function for r in c.requirements}
    if c.primary_requirement and c.primary_requirement not in req_functions:
        errors.append(ValidationError(
            code="PRIMARY_REQUIREMENT_NOT_FOUND",
            message=f"primary_requirement {c.primary_requirement!r} "
                    f"is not among requirements {sorted(req_functions)}",
            location=f"{loc}.primary_requirement",
        ))

    # Per-requirement checks
    for j, r in enumerate(c.requirements):
        _validate_requirement(r, f"{loc}.requirements[{j}]", errors)

    # primary_family consistency:
    # All primary algorithms in primary_requirement must share the
    # same family, and it must equal primary_family.
    if c.primary_requirement and c.primary_requirement in req_functions:
        primary_req = next(
            r for r in c.requirements if r.function == c.primary_requirement
        )
        if primary_req.primary:
            families_of_primaries = set()
            for a in primary_req.primary:
                fam = ALGORITHMS[a].family if a in ALGORITHMS else None
                if fam is not None:
                    families_of_primaries.add(fam)

            if len(families_of_primaries) > 1:
                errors.append(ValidationError(
                    code="PRIMARY_FAMILY_INCONSISTENT",
                    message=f"Primary algorithms in {c.primary_requirement!r} "
                            f"span multiple families {sorted(families_of_primaries)}; "
                            f"v0.1.0 does not model multi-family primaries",
                    location=f"{loc}.requirements[primary={c.primary_requirement!r}]",
                ))
            elif len(families_of_primaries) == 1:
                actual_family = next(iter(families_of_primaries))
                if c.primary_family and actual_family != c.primary_family:
                    errors.append(ValidationError(
                        code="PRIMARY_FAMILY_INCONSISTENT",
                        message=f"primary_family is {c.primary_family!r} "
                                f"but primary algorithms are in family "
                                f"{actual_family!r}",
                        location=f"{loc}.primary_family",
                    ))


def _validate_requirement(
    r: Requirement,
    loc: str,
    errors: List[ValidationError],
) -> None:
    # Function must be known
    if not r.function:
        errors.append(ValidationError(
            code="EMPTY_FUNCTION",
            message="Requirement function must not be empty",
            location=f"{loc}.function",
        ))
        return
    if r.function not in ALLOWED_FUNCTIONS:
        errors.append(ValidationError(
            code="UNKNOWN_FUNCTION",
            message=f"Unknown function {r.function!r}; "
                    f"allowed: {sorted(ALLOWED_FUNCTIONS)}",
            location=f"{loc}.function",
        ))
        return

    # Primary list must not be empty
    if not r.primary:
        errors.append(ValidationError(
            code="PRIMARY_MISSING",
            message="Requirement primary list must not be empty",
            location=f"{loc}.primary",
        ))

    # Each primary algorithm: known and serves the function
    for k, a in enumerate(r.primary):
        _validate_algorithm_use(a, r.function, f"{loc}.primary[{k}]", errors)

    # Each substitute: known and serves the function
    for k, a in enumerate(r.substitutes):
        _validate_algorithm_use(a, r.function, f"{loc}.substitutes[{k}]", errors)

    # v0.2.0: validate implementation_paths
    _validate_implementation_paths(r, loc, errors)


def _validate_algorithm_use(
    name: str,
    function: str,
    loc: str,
    errors: List[ValidationError],
) -> None:
    if not is_known_algorithm(name):
        errors.append(ValidationError(
            code="UNKNOWN_ALGORITHM",
            message=f"Unknown algorithm {name!r}; "
                    f"known: {sorted(ALGORITHMS.keys())}",
            location=loc,
        ))
        return

    if not algorithm_serves_function(name, function):
        errors.append(ValidationError(
            code="ALGORITHM_FUNCTION_MISMATCH",
            message=f"Algorithm {name!r} does not serve function "
                    f"{function!r}; supported: "
                    f"{sorted(ALGORITHMS[name].supported_functions)}",
            location=loc,
        ))


def _validate_implementation_paths(
    r: Requirement,
    loc: str,
    errors: List[ValidationError],
) -> None:
    """Validate v0.2.0 implementation_paths for a single requirement."""
    paths = r.implementation_paths
    if not paths:
        return

    allowed_algorithms = set(r.primary) | set(r.substitutes)
    seen_pairs: set = set()

    for k, p in enumerate(paths):
        ploc = f"{loc}.implementation_paths[{k}]"

        if not p.algorithm:
            errors.append(ValidationError(
                code="IMPLEMENTATION_PATH_MISSING_ALGORITHM",
                message="implementation_path.algorithm must not be empty",
                location=f"{ploc}.algorithm",
            ))
            continue

        if not p.implementation:
            errors.append(ValidationError(
                code="IMPLEMENTATION_PATH_MISSING_IMPLEMENTATION",
                message="implementation_path.implementation must not be empty",
                location=f"{ploc}.implementation",
            ))
            continue

        if p.algorithm not in allowed_algorithms:
            errors.append(ValidationError(
                code="IMPLEMENTATION_PATH_UNKNOWN_ALGORITHM",
                message=f"Algorithm {p.algorithm!r} is not in primary or "
                        f"substitutes for this requirement; "
                        f"allowed: {sorted(allowed_algorithms)}",
                location=f"{ploc}.algorithm",
            ))
            continue

        if not algorithm_serves_function(p.algorithm, r.function):
            errors.append(ValidationError(
                code="IMPLEMENTATION_PATH_FUNCTION_MISMATCH",
                message=f"Algorithm {p.algorithm!r} does not serve function "
                        f"{r.function!r}",
                location=f"{ploc}.algorithm",
            ))
            continue

        pair = (p.algorithm, p.implementation)
        if pair in seen_pairs:
            errors.append(ValidationError(
                code="IMPLEMENTATION_PATH_DUPLICATE",
                message=f"Duplicate implementation path "
                        f"({p.algorithm!r}, {p.implementation!r})",
                location=ploc,
            ))
        else:
            seen_pairs.add(pair)


def _validate_implementation_dependencies(
    config: Configuration,
    errors: List[ValidationError],
) -> None:
    """Validate v0.2.0-beta implementation_dependencies."""
    deps = config.implementation_dependencies
    if not deps:
        return

    # Collect all implementation labels used anywhere:
    # - component-level `implementation`
    # - any path's `implementation`
    used_implementations: set = set()
    for c in config.components:
        used_implementations.add(c.implementation)
        for r in c.requirements:
            for path in r.implementation_paths:
                used_implementations.add(path.implementation)

    for impl_name, dep_list in deps.items():
        if impl_name not in used_implementations:
            errors.append(ValidationError(
                code="IMPLEMENTATION_DEPENDENCIES_UNKNOWN_IMPLEMENTATION",
                message=f"Implementation {impl_name!r} is declared in "
                        f"implementation_dependencies but is not used by any component",
                location=f"implementation_dependencies[{impl_name!r}]",
            ))
            continue

        seen: set = set()
        for j, dep in enumerate(dep_list):
            if not dep or not dep.strip():
                errors.append(ValidationError(
                    code="IMPLEMENTATION_DEPENDENCIES_INVALID_NAME",
                    message=f"Dependency identifier must be non-empty",
                    location=f"implementation_dependencies[{impl_name!r}][{j}]",
                ))
                continue
            if dep in seen:
                errors.append(ValidationError(
                    code="IMPLEMENTATION_DEPENDENCIES_DUPLICATE",
                    message=f"Duplicate dependency {dep!r} under "
                            f"implementation {impl_name!r}",
                    location=f"implementation_dependencies[{impl_name!r}][{j}]",
                ))
            else:
                seen.add(dep)


def validate_scenario(
    config: Configuration,
    scenario: Scenario,
) -> List[ValidationError]:
    """Validate a failure scenario against a valid configuration.

    Caller must validate the configuration first (validate_config).
    This function assumes the configuration is semantically valid.
    """
    errors: List[ValidationError] = []

    # Collect known names
    used_implementations: set = set()
    for c in config.components:
        used_implementations.add(c.implementation)
        for r in c.requirements:
            for path in r.implementation_paths:
                used_implementations.add(path.implementation)

    # Known dependencies: declared (beta) + possible (v0.3.0)
    known_dependencies: set = set()
    for dep_list in config.implementation_dependencies.values():
        known_dependencies.update(dep_list)
    for entry in config.dependency_uncertainty.values():
        known_dependencies.update(entry.declared)
        known_dependencies.update(entry.possible)

    # --- failed_implementations ---
    for j, name in enumerate(scenario.failed_implementations):
        loc = f"scenario.failed_implementations[{j}]"
        if not isinstance(name, str):
            errors.append(ValidationError(
                code="FAILURE_SCENARIO_NON_STRING",
                message=f"Implementation name must be a string, "
                        f"got {type(name).__name__}",
                location=loc,
            ))
            continue
        if not name or not name.strip():
            errors.append(ValidationError(
                code="FAILURE_SCENARIO_EMPTY_NAME",
                message="Implementation name must not be empty",
                location=loc,
            ))
            continue
        if name not in used_implementations:
            errors.append(ValidationError(
                code="FAILURE_SCENARIO_UNKNOWN_IMPLEMENTATION",
                message=f"Unknown implementation {name!r}; "
                        f"known: {sorted(used_implementations)}",
                location=loc,
            ))

    # --- failed_dependencies ---
    for j, name in enumerate(scenario.failed_dependencies):
        loc = f"scenario.failed_dependencies[{j}]"
        if not isinstance(name, str):
            errors.append(ValidationError(
                code="FAILURE_SCENARIO_NON_STRING",
                message=f"Dependency name must be a string, "
                        f"got {type(name).__name__}",
                location=loc,
            ))
            continue
        if not name or not name.strip():
            errors.append(ValidationError(
                code="FAILURE_SCENARIO_EMPTY_NAME",
                message="Dependency name must not be empty",
                location=loc,
            ))
            continue
        if name not in known_dependencies:
            errors.append(ValidationError(
                code="FAILURE_SCENARIO_UNKNOWN_DEPENDENCY",
                message=f"Unknown dependency {name!r}; "
                        f"known (declared or possible): {sorted(known_dependencies)}",
                location=loc,
            ))

    return errors


def _validate_dependency_uncertainty(
    config: Configuration,
    errors: List[ValidationError],
) -> None:
    """Validate v0.3.0 dependency_uncertainty."""
    unc = config.dependency_uncertainty
    if not unc:
        return

    # Collect all implementations used anywhere
    used_implementations: set = set()
    for c in config.components:
        used_implementations.add(c.implementation)
        for r in c.requirements:
            for path in r.implementation_paths:
                used_implementations.add(path.implementation)

    for impl_name, entry in unc.items():
        # DEPENDENCY_UNCERTAINTY_UNKNOWN_IMPLEMENTATION
        if impl_name not in used_implementations:
            errors.append(ValidationError(
                code="DEPENDENCY_UNCERTAINTY_UNKNOWN_IMPLEMENTATION",
                message=f"Implementation {impl_name!r} is declared in "
                        f"dependency_uncertainty but is not used by any "
                        f"component or path",
                location=f"dependency_uncertainty[{impl_name!r}]",
            ))
            continue

        # DEPENDENCY_UNCERTAINTY_INVALID_NAME + DUPLICATE for declared
        seen_declared: set = set()
        for j, dep in enumerate(entry.declared):
            if not dep or not dep.strip():
                errors.append(ValidationError(
                    code="DEPENDENCY_UNCERTAINTY_INVALID_NAME",
                    message="Declared dependency identifier must be non-empty",
                    location=f"dependency_uncertainty[{impl_name!r}].declared[{j}]",
                ))
                continue
            if dep in seen_declared:
                errors.append(ValidationError(
                    code="DEPENDENCY_UNCERTAINTY_DUPLICATE",
                    message=f"Duplicate declared dependency {dep!r} under "
                            f"implementation {impl_name!r}",
                    location=f"dependency_uncertainty[{impl_name!r}].declared[{j}]",
                ))
            else:
                seen_declared.add(dep)

        # DEPENDENCY_UNCERTAINTY_INVALID_NAME + DUPLICATE for possible
        seen_possible: set = set()
        for j, dep in enumerate(entry.possible):
            if not dep or not dep.strip():
                errors.append(ValidationError(
                    code="DEPENDENCY_UNCERTAINTY_INVALID_NAME",
                    message="Possible dependency identifier must be non-empty",
                    location=f"dependency_uncertainty[{impl_name!r}].possible[{j}]",
                ))
                continue
            if dep in seen_possible:
                errors.append(ValidationError(
                    code="DEPENDENCY_UNCERTAINTY_DUPLICATE",
                    message=f"Duplicate possible dependency {dep!r} under "
                            f"implementation {impl_name!r}",
                    location=f"dependency_uncertainty[{impl_name!r}].possible[{j}]",
                ))
            else:
                seen_possible.add(dep)

        # DEPENDENCY_UNCERTAINTY_DECLARED_MISMATCH
        if impl_name in config.implementation_dependencies:
            beta_declared = set(config.implementation_dependencies[impl_name])
            v3_declared = set(entry.declared)
            if beta_declared != v3_declared:
                errors.append(ValidationError(
                    code="DEPENDENCY_UNCERTAINTY_DECLARED_MISMATCH",
                    message=f"declared under dependency_uncertainty "
                            f"({sorted(v3_declared)}) does not match "
                            f"implementation_dependencies "
                            f"({sorted(beta_declared)}) for {impl_name!r}",
                    location=f"dependency_uncertainty[{impl_name!r}].declared",
                ))


def _validate_correlation_groups(
    config: Configuration, errors: List[ValidationError]
) -> None:
    """v0.4.0: validate declared correlation groups.

    A correlation group declares a shared failure unit. Membership does
    not assert statistical correlation, identical implementation, or any
    probability. It asserts that all members fail together.
    """
    if not config.correlation_groups:
        return

    known_deps: set = set()
    for deps in config.implementation_dependencies.values():
        known_deps.update(deps)
    for entry in config.dependency_uncertainty.values():
        known_deps.update(entry.declared)


    for group_name, members in config.correlation_groups.items():
        if not members:
            errors.append(
                ValidationError(
                    code="E40_CORRELATION_GROUP_EMPTY",
                    message=f"Correlation group {group_name!r} has no members",
                    location=f"correlation_groups[{group_name!r}]",
                )
            )
            continue

        for dep in members:
            if dep not in known_deps:
                errors.append(
                    ValidationError(
                        code="E41_CORRELATION_GROUP_UNKNOWN_DEP",
                        message=(
                            f"Dependency {dep!r} in group {group_name!r} "
                            f"is not declared in any implementation"
                        ),
                        location=f"correlation_groups[{group_name!r}]",
                    )
                )
                continue


def _validate_quantum_resources(
    config: Configuration, errors: List[ValidationError]
) -> None:
    """v0.6.0: validate quantum_resources entries.

    See docs/v0.6.0/resource_model.md and quantum_horizon_spec.md.
    """
    if not config.quantum_resources:
        return

    ALLOWED_DIMENSIONS = {
        "logical_qubits",
        "t_depth",
        "t_count",
        "max_qubits_per_gate",
    }
    VALID_STATES = {
        "estimate_available",
        "no_published_estimate",
        "no_known_attack",
        "unknown",
    }

    for alg_name, entry in config.quantum_resources.items():
        # E50: unknown algorithm (must be in taxonomy ALGORITHMS)
        if alg_name not in ALGORITHMS:
            errors.append(
                ValidationError(
                    code="E50_QUANTUM_UNKNOWN_ALGORITHM",
                    message=f"Algorithm {alg_name!r} is not in the taxonomy",
                    location=f"quantum_resources[{alg_name!r}]",
                )
            )
            continue

        # E52: malformed resource_vector
        if entry.resource_vector is not None:
            for dim, val in entry.resource_vector.items():
                if dim not in ALLOWED_DIMENSIONS:
                    errors.append(
                        ValidationError(
                            code="E52_QUANTUM_MALFORMED_VECTOR",
                            message=(
                                f"Dimension {dim!r} is not allowed; "
                                f"allowed: {sorted(ALLOWED_DIMENSIONS)}"
                            ),
                            location=f"quantum_resources[{alg_name!r}].resource_vector[{dim!r}]",
                        )
                    )
                if not isinstance(val, int) or val < 0:
                    errors.append(
                        ValidationError(
                            code="E52_QUANTUM_MALFORMED_VECTOR",
                            message=(
                                f"Dimension {dim!r} must be a non-negative "
                                f"integer, got {val!r}"
                            ),
                            location=f"quantum_resources[{alg_name!r}].resource_vector[{dim!r}]",
                        )
                    )

        # E51: estimate_available requires resource_vector + source + assumption_set
        if entry.state == "estimate_available":
            if entry.resource_vector is None:
                errors.append(
                    ValidationError(
                        code="E51_QUANTUM_MISSING_SOURCE",
                        message=(
                            "estimate_available requires resource_vector"
                        ),
                        location=f"quantum_resources[{alg_name!r}].resource_vector",
                    )
                )
            if not entry.source:
                errors.append(
                    ValidationError(
                        code="E51_QUANTUM_MISSING_SOURCE",
                        message="estimate_available requires source",
                        location=f"quantum_resources[{alg_name!r}].source",
                    )
                )
            if not entry.assumption_set:
                errors.append(
                    ValidationError(
                        code="E51_QUANTUM_MISSING_SOURCE",
                        message="estimate_available requires assumption_set",
                        location=f"quantum_resources[{alg_name!r}].assumption_set",
                    )
                )

        # E53: no_published_estimate / no_known_attack / unknown must not have resource_vector
        if entry.state in (
            "no_published_estimate",
            "no_known_attack",
            "unknown",
        ):
            if entry.resource_vector is not None:
                errors.append(
                    ValidationError(
                        code="E53_QUANTUM_INCONSISTENT_STATE",
                        message=(
                            f"{entry.state} must not have resource_vector; "
                            f"got {entry.resource_vector!r}"
                        ),
                        location=f"quantum_resources[{alg_name!r}].resource_vector",
                    )
                )

def validate_temporal(config: Configuration) -> List[ValidationError]:
    """v0.7.0: validate temporal correlation fields (E60).

    E61, E62, E64 are enforced in load_config (structural).
    E63 is enforced at query time in temporal.py.
    """
    errors: List[ValidationError] = []

    # E60: t_min < t_max
    if config.temporal_horizon is not None:
        t_min, t_max = config.temporal_horizon
        if t_min >= t_max:
            errors.append(ValidationError(
                code="E60_TEMPORAL_HORIZON_INVALID",
                message=f"temporal_horizon t_min ({t_min}) must be < t_max ({t_max})",
                location="temporal_horizon",
            ))

    return errors

def validate_scheduling(config: Configuration) -> List[ValidationError]:
    """v0.8.0: validate migration scheduling inputs (E70-E74)."""
    from .scheduling import compute_schedule

    errors: List[ValidationError] = []
    schedule = compute_schedule(config)
    for err in schedule.errors:
        code = err.split(":")[0]
        errors.append(ValidationError(
            code=code,
            message=err,
            location="scheduling",
        ))
    return errors

