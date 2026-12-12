"""CryptoDiversity — Report generation and analysis orchestration.

This module defines:
  - dataclasses for Report and its sub-components,
  - analyze(): full analysis for a VALID configuration,
  - analyze_checked(): validates first, then analyzes,
  - serialization helpers (to JSON-compatible dict, to CSV rows).
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from typing import Any, Dict, List, Optional, Union

from .config import Configuration, Scenario, ValidationError
from .metrics import (
    compute_all_impl_exposures,
    compute_all_impl_impacts,
    compute_all_impl_resiliences,
    compute_all_impacts,
    compute_capable_under,
    compute_hhi,
    compute_impact_scenario,
    compute_impact_corr_all,
    compute_uncertainty_bounds,
    compute_quantum_exposure,
    compute_impact_corr_all,
)
from .taxonomy import TAXONOMY_STATUS, TAXONOMY_VERSION

__version__ = "0.1.0"


# ---------------------------------------------------------------------------
# Report dataclasses
# ---------------------------------------------------------------------------

@dataclass
class FamilyImpact:
    family: str
    impact: float
    incapable_components: List[str]


@dataclass
class ImplementationExposure:
    implementation: str
    exposure: float
    dependent_components: List[str]


@dataclass
class ImplementationImpact:
    implementation: str
    scope: str
    impact: float
    incapable_components: List[str]


@dataclass
class ImplementationResilience:
    implementation: str
    scope: str
    resilience: float


@dataclass
class ScenarioImpact:
    failed_implementations: List[str]
    failed_dependencies: List[str]
    impact: float
    incapable_components: List[str]


@dataclass
class UncertaintyBounds:
    failed_implementations: List[str]
    failed_dependencies: List[str]
    impact_min: float
    impact_max: float
    incapable_min: List[str]
    incapable_max: List[str]



@dataclass
class CorrelationGroupImpact:
    group: str
    impact: float
    failed_dependencies: List[str]
    incapable_components: List[str]


@dataclass
class CorrelationBounds:
    per_group: List[CorrelationGroupImpact]
    max_impact: float
    max_group: Optional[str]
    combined_impact: float
    combined_incapable: List[str]
    num_groups: int

@dataclass
class QuantumExposureComponent:
    component_id: str
    algorithm: Optional[str]
    outcome: str
    reason: Optional[str]


@dataclass
class QuantumExposure:
    budget: Dict[str, int]
    n_components: int
    n_comparable: int
    n_within: int
    n_exceeds: int
    n_not_comparable: int
    exposure: Any
    coverage: float
    per_component: List[QuantumExposureComponent]
    per_family: Dict[str, Dict[str, Any]]
@dataclass
class ComponentResult:
    id: str
    primary_family: str
    capable_under: Dict[str, bool]


@dataclass
class TemporalCoveragePoint:
    """v0.7.0: coverage at a specific time point."""
    t: float
    coverage: Union[float, str]  # float in [0,1] or "not_evaluable"
    active_groups: List[str]
    affected_count: int


@dataclass
class TemporalResult:
    """v0.7.0: temporal correlation analysis result."""
    t_min: float
    t_max: float
    time_unit: Optional[str]
    change_points: List[float]
    coverage_at_points: List[TemporalCoveragePoint]
    n_intervals: int
    n_groups: int


@dataclass
class Report:
    configuration_id: str
    hhi: float
    family_impact: Dict[str, FamilyImpact]
    implementation_exposure: Dict[str, ImplementationExposure]
    implementation_impact: List[ImplementationImpact]
    implementation_resilience: List[ImplementationResilience]
    scenario_impact: Optional[ScenarioImpact]
    uncertainty_bounds: Optional[UncertaintyBounds]
    component_results: List[ComponentResult]
    warnings: List[str]
    taxonomy_version: str
    taxonomy_status: str
    tool_version: str
    correlation: Optional[CorrelationBounds] = None
    quantum_exposure: Optional[QuantumExposure] = None
    temporal: Optional[TemporalResult] = None
    migration_schedule: Optional["MigrationSchedule"] = None


# ---------------------------------------------------------------------------
# Analysis
# ---------------------------------------------------------------------------

_WARNING_NO_ALT_IMPL = (
    "v0.2.0: implementation paths are modeled. "
    "If a configuration has no explicit implementation_paths, "
    "the component-level implementation is inherited (single path)."
)


def compute_temporal(config: Configuration) -> Optional[TemporalResult]:
    """v0.7.0: compute temporal correlation summary.

    Returns None if config has no temporal_horizon.
    """
    if config.temporal_horizon is None:
        return None

    from .temporal import change_points as _cp, coverage_at, groups_at, affected_at

    t_min, t_max = config.temporal_horizon
    cps = _cp(config)

    coverage_points: List[TemporalCoveragePoint] = []
    for t in cps:
        cov = coverage_at(config, t)
        active = groups_at(config, t)
        affected = affected_at(config, t)
        coverage_points.append(TemporalCoveragePoint(
            t=t,
            coverage=cov,
            active_groups=active,
            affected_count=len(affected),
        ))

    unique_groups = {iv.group_id for iv in config.correlation_intervals}

    return TemporalResult(
        t_min=t_min,
        t_max=t_max,
        time_unit=config.time_unit,
        change_points=cps,
        coverage_at_points=coverage_points,
        n_intervals=len(config.correlation_intervals),
        n_groups=len(unique_groups),
    )


def analyze(
    config: Configuration,
    scenario: Optional[Scenario] = None,
    with_bounds: bool = False,
    with_correlation: bool = False,
    with_quantum_exposure: bool = False,
    with_temporal: bool = False,
    with_schedule: bool = False,
) -> Report:
    """Full analysis. Requires a valid config.

    If `scenario` is provided, it is validated against the config
    before analysis. If validation fails, a ValueError is raised.

    If `with_bounds` is True, `scenario` is required and the report
    includes `uncertainty_bounds` (v0.3.0).

    Caller must call validate_config() first (or use analyze_checked).
    """
    if with_bounds and scenario is None:
        raise ValueError(
            "with_bounds=True requires a scenario; "
            "call analyze(config, scenario, with_bounds=True)"
        )

    if scenario is not None:
        from .validate import validate_scenario
        scenario_errors = validate_scenario(config, scenario)
        if scenario_errors:
            raise ValueError(
                f"Invalid failure scenario: "
                f"{[e.code for e in scenario_errors]}"
            )

    hhi = compute_hhi(config)
    impacts_raw = compute_all_impacts(config)
    exposures_raw = compute_all_impl_exposures(config)
    impl_impacts_raw = compute_all_impl_impacts(config, scope="whole_library")
    impl_resilience_raw = compute_all_impl_resiliences(config, scope="whole_library")
    capable_raw = compute_capable_under(config)

    family_impact = {
        fam: FamilyImpact(
            family=d["family"],
            impact=d["impact"],
            incapable_components=list(d["incapable_components"]),
        )
        for fam, d in impacts_raw.items()
    }
    implementation_exposure = {
        impl: ImplementationExposure(
            implementation=d["implementation"],
            exposure=d["exposure"],
            dependent_components=list(d["dependent_components"]),
        )
        for impl, d in exposures_raw.items()
    }
    implementation_impact = [
        ImplementationImpact(
            implementation=d["implementation"],
            scope=d["scope"],
            impact=d["impact"],
            incapable_components=list(d["incapable_components"]),
        )
        for d in impl_impacts_raw
    ]

    implementation_resilience = [
        ImplementationResilience(
            implementation=d["implementation"],
            scope=d["scope"],
            resilience=d["resilience"],
        )
        for d in impl_resilience_raw
    ]

    scenario_impact = None
    uncertainty_bounds = None
    if scenario is not None:
        scenario_result = compute_impact_scenario(config, scenario)
        scenario_impact = ScenarioImpact(
            failed_implementations=list(scenario.failed_implementations),
            failed_dependencies=list(scenario.failed_dependencies),
            impact=scenario_result["impact"],
            incapable_components=list(scenario_result["incapable_components"]),
        )
        if with_bounds:
            bounds_result = compute_uncertainty_bounds(config, scenario)
            uncertainty_bounds = UncertaintyBounds(
                failed_implementations=list(scenario.failed_implementations),
                failed_dependencies=list(scenario.failed_dependencies),
                impact_min=bounds_result["impact_min"],
                impact_max=bounds_result["impact_max"],
                incapable_min=list(bounds_result["incapable_min"]),
                incapable_max=list(bounds_result["incapable_max"]),
            )
    correlation = None
    if with_correlation and config.correlation_groups:
        corr_raw = compute_impact_corr_all(config)
        correlation = CorrelationBounds(
            per_group=[
                CorrelationGroupImpact(
                    group=g,
                    impact=d["impact"],
                    failed_dependencies=list(d["failed_dependencies"]),
                    incapable_components=list(d["incapable_components"]),
                )
                for g, d in corr_raw["per_group"].items()
            ],
            max_impact=corr_raw["max_impact"],
            max_group=corr_raw["max_group"],
            combined_impact=corr_raw["combined_impact"],
            combined_incapable=list(corr_raw["combined_incapable"]),
            num_groups=corr_raw["num_groups"],
        )

    quantum_exposure = None
    if with_quantum_exposure:
        qe_raw = compute_quantum_exposure(config)
        quantum_exposure = QuantumExposure(
            budget=qe_raw["budget"],
            n_components=qe_raw["n_components"],
            n_comparable=qe_raw["n_comparable"],
            n_within=qe_raw["n_within"],
            n_exceeds=qe_raw["n_exceeds"],
            n_not_comparable=qe_raw["n_not_comparable"],
            exposure=qe_raw["exposure"],
            coverage=qe_raw["coverage"],
            per_component=[
                QuantumExposureComponent(
                    component_id=c["component_id"],
                    algorithm=c["algorithm"],
                    outcome=c["outcome"],
                    reason=c["reason"],
                )
                for c in qe_raw["per_component"]
            ],
            per_family=qe_raw["per_family"],
        )

    temporal = None
    if with_temporal:
        temporal = compute_temporal(config)

    migration_schedule = None
    if with_schedule:
        from .scheduling import compute_schedule
        migration_schedule = compute_schedule(config)

    component_results = [
        ComponentResult(
            id=c.id,
            primary_family=c.primary_family,
            capable_under=dict(capable_raw[c.id]),
        )
        for c in config.components
    ]

    return Report(
        configuration_id=config.id,
        hhi=hhi,
        family_impact=family_impact,
        implementation_exposure=implementation_exposure,
        implementation_impact=implementation_impact,
        implementation_resilience=implementation_resilience,
        scenario_impact=scenario_impact,
        uncertainty_bounds=uncertainty_bounds,
        correlation=correlation,
        quantum_exposure=quantum_exposure,
        temporal=temporal,
        migration_schedule=migration_schedule,
        component_results=component_results,
        warnings=[_WARNING_NO_ALT_IMPL],
        taxonomy_version=TAXONOMY_VERSION,
        taxonomy_status=TAXONOMY_STATUS,
        tool_version=__version__,
    )


def analyze_checked(
    config: Configuration,
) -> Union[Report, List[ValidationError]]:
    """Validate first. If invalid, return the error list.
    If valid, return a Report."""
    from .validate import validate_config
    errors = validate_config(config)
    if errors:
        return errors
    return analyze(config)


# ---------------------------------------------------------------------------
# Serialization
# ---------------------------------------------------------------------------

def report_to_dict(report: Report) -> Dict[str, Any]:
    """Convert a Report to a JSON-serializable dict."""
    return {
        "configuration_id": report.configuration_id,
        "hhi": report.hhi,
        "family_impact": {
            fam: {
                "family": fi.family,
                "impact": fi.impact,
                "incapable_components": fi.incapable_components,
            }
            for fam, fi in report.family_impact.items()
        },
        "implementation_exposure": {
            impl: {
                "implementation": ie.implementation,
                "exposure": ie.exposure,
                "dependent_components": ie.dependent_components,
            }
            for impl, ie in report.implementation_exposure.items()
        },
        "implementation_impact": [
            {
                "implementation": ii.implementation,
                "scope": ii.scope,
                "impact": ii.impact,
                "incapable_components": ii.incapable_components,
            }
            for ii in report.implementation_impact
        ],
        "implementation_resilience": [
            {
                "implementation": ir.implementation,
                "scope": ir.scope,
                "resilience": ir.resilience,
            }
            for ir in report.implementation_resilience
        ],
        "scenario_impact": (
            {
                "failed_implementations": report.scenario_impact.failed_implementations,
                "failed_dependencies": report.scenario_impact.failed_dependencies,
                "impact": report.scenario_impact.impact,
                "incapable_components": report.scenario_impact.incapable_components,
            }
            if report.scenario_impact is not None
            else None
        ),
        "uncertainty_bounds": (
            {
                "failed_implementations": report.uncertainty_bounds.failed_implementations,
                "failed_dependencies": report.uncertainty_bounds.failed_dependencies,
                "impact_min": report.uncertainty_bounds.impact_min,
                "impact_max": report.uncertainty_bounds.impact_max,
                "incapable_min": report.uncertainty_bounds.incapable_min,
                "incapable_max": report.uncertainty_bounds.incapable_max,
            }
            if report.uncertainty_bounds is not None
            else None
        ),
        "correlation": (
            {
                "num_groups": report.correlation.num_groups,
                "max_impact": report.correlation.max_impact,
                "max_group": report.correlation.max_group,
                "combined_impact": report.correlation.combined_impact,
                "combined_incapable": report.correlation.combined_incapable,
                "per_group": [
                    {
                        "group": g.group,
                        "impact": g.impact,
                        "failed_dependencies": g.failed_dependencies,
                        "incapable_components": g.incapable_components,
                    }
                    for g in report.correlation.per_group
                ],
            }
            if report.correlation is not None
            else None
        ),
        "quantum_exposure": (
            {
                "budget": report.quantum_exposure.budget,
                "n_components": report.quantum_exposure.n_components,
                "n_comparable": report.quantum_exposure.n_comparable,
                "n_within": report.quantum_exposure.n_within,
                "n_exceeds": report.quantum_exposure.n_exceeds,
                "n_not_comparable": report.quantum_exposure.n_not_comparable,
                "exposure": report.quantum_exposure.exposure,
                "coverage": report.quantum_exposure.coverage,
                "per_component": [
                    {
                        "component_id": c.component_id,
                        "algorithm": c.algorithm,
                        "outcome": c.outcome,
                        "reason": c.reason,
                    }
                    for c in report.quantum_exposure.per_component
                ],
                "per_family": report.quantum_exposure.per_family,
            }
            if report.quantum_exposure is not None
            else None
        ),
        "temporal": (
            {
                "t_min": report.temporal.t_min,
                "t_max": report.temporal.t_max,
                "time_unit": report.temporal.time_unit,
                "change_points": report.temporal.change_points,
                "n_intervals": report.temporal.n_intervals,
                "n_groups": report.temporal.n_groups,
                "coverage_at_points": [
                    {
                        "t": cp.t,
                        "coverage": cp.coverage,
                        "active_groups": cp.active_groups,
                        "affected_count": cp.affected_count,
                    }
                    for cp in report.temporal.coverage_at_points
                ],
            }
            if report.temporal is not None
            else None
        ),
        "migration_schedule": (
            {
                "feasible": report.migration_schedule.feasible,
                "makespan": report.migration_schedule.makespan,
                "unclassified": report.migration_schedule.unclassified,
                "errors": report.migration_schedule.errors,
                "tasks": [
                    {
                        "component_id": t.component_id,
                        "priority_rank": t.priority_rank,
                        "priority_bucket": t.priority_bucket,
                        "start_time": t.start_time,
                        "end_time": t.end_time,
                        "resources": t.resources,
                    }
                    for t in report.migration_schedule.tasks
                ],
            }
            if report.migration_schedule is not None
            else None
        ),
        "component_results": [
            {
                "id": cr.id,
                "primary_family": cr.primary_family,
                "capable_under": cr.capable_under,
            }
            for cr in report.component_results
        ],
        "warnings": report.warnings,
        "taxonomy_version": report.taxonomy_version,
        "taxonomy_status": report.taxonomy_status,
        "tool_version": report.tool_version,
    }


def report_to_json(report: Report, pretty: bool = False) -> str:
    """Serialize a Report to a JSON string."""
    d = report_to_dict(report)
    if pretty:
        return json.dumps(d, indent=2, ensure_ascii=False)
    return json.dumps(d, ensure_ascii=False)


def report_to_csv_rows(report: Report) -> List[Dict[str, Any]]:
    """Convert a Report to a list of CSV rows (one row per metric)."""
    rows: List[Dict[str, Any]] = []
    cid = report.configuration_id
    rows.append({"config_id": cid, "metric": "hhi", "key": "", "value": report.hhi})
    for fam, fi in report.family_impact.items():
        rows.append({"config_id": cid, "metric": "family_impact",
                     "key": fam, "value": fi.impact})
    for impl, ie in report.implementation_exposure.items():
        rows.append({"config_id": cid, "metric": "impl_exposure",
                     "key": impl, "value": ie.exposure})
    for ii in report.implementation_impact:
        rows.append({"config_id": cid, "metric": "impl_impact",
                     "key": f"{ii.implementation}:{ii.scope}",
                     "value": ii.impact})
    for ir in report.implementation_resilience:
        rows.append({"config_id": cid, "metric": "impl_resilience",
                     "key": f"{ir.implementation}:{ir.scope}",
                     "value": ir.resilience})
    if report.scenario_impact is not None:
        rows.append({"config_id": cid, "metric": "scenario_impact",
                     "key": "scenario",
                     "value": report.scenario_impact.impact})
    if report.uncertainty_bounds is not None:
        rows.append({"config_id": cid, "metric": "impact_min",
                     "key": "scenario",
                     "value": report.uncertainty_bounds.impact_min})
        rows.append({"config_id": cid, "metric": "impact_max",
                     "key": "scenario",
                     "value": report.uncertainty_bounds.impact_max})
    return rows
