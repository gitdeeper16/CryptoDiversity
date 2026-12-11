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
