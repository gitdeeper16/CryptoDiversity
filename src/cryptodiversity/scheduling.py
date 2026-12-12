"""v0.8.0 — Migration Scheduling.

Deterministic Serial Schedule Generation Scheme (SGS).

See docs/v0.8.0/migration_scheduling_spec.md for the full specification.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Dict, List, Optional

if TYPE_CHECKING:
    from .config import Configuration


class SchedulingError(ValueError):
    """Raised for invalid scheduling inputs."""


@dataclass
class ScheduledTask:
    component_id: str
    priority_rank: int
    priority_bucket: str  # "ranked" | "unclassified"
    start_time: float
    end_time: float
    resources: Dict[str, float] = field(default_factory=dict)


@dataclass
class MigrationSchedule:
    feasible: bool
    tasks: List[ScheduledTask] = field(default_factory=list)
    errors: List[str] = field(default_factory=list)
    makespan: float = 0.0
    unclassified: List[str] = field(default_factory=list)


def _compute_priority(config: "Configuration") -> Dict[str, int]:
    """Return {component_id: priority_rank} (0 = highest).

    Lexicographic order:
      1. Impact_corr_max (higher -> higher priority)
      2. Quantum_Resource_Exposure (within_budget=1.0 > exceeds_budget=0.0;
         not_comparable -> unclassified)
      3. Coverage (higher -> higher priority)
      4. component_id (ascending)
    """
    # We need Impact_corr_max. Use report-level computation.
    from .metrics import compute_impact_corr_all

    corr = compute_impact_corr_all(config) if config.correlation_groups else {"max_impact": 0.0}

    # Quantum exposure per component
    from .metrics import compute_quantum_exposure
    qe = compute_quantum_exposure(config) if config.quantum_resources else {"per_component": []}
    qe_by_comp = {c["component_id"]: c["outcome"] for c in qe.get("per_component", [])}

    ranked: List[str] = []
    unclassified: List[str] = []

    def _key(cid: str):
        outcome = qe_by_comp.get(cid, "no_data")
        if outcome == "not_comparable":
            return None
        qe_val = 1.0 if outcome == "within_budget" else 0.0
        return (corr.get("max_impact", 0.0), qe_val, 0.0, cid)

    for comp in config.components:
        cid = comp.id
        outcome = qe_by_comp.get(cid, "no_data")
        if outcome == "not_comparable":
            unclassified.append(cid)
        else:
            ranked.append(cid)

    # Sort ranked
    def _sort_key(cid: str):
        outcome = qe_by_comp.get(cid, "no_data")
        qe_val = 1.0 if outcome == "within_budget" else 0.0
        return (-corr.get("max_impact", 0.0), -qe_val, cid)

    ranked.sort(key=_sort_key)
    unclassified.sort()

    result = {}
    for i, cid in enumerate(ranked):
        result[cid] = i
    for i, cid in enumerate(unclassified):
        result[cid] = len(ranked) + i

    return result, set(unclassified)


def compute_schedule(config: "Configuration") -> MigrationSchedule:
    """Compute a deterministic migration schedule (Serial SGS)."""
    errors: List[str] = []

    # 1. Validate durations
    durations: Dict[str, float] = {}
    for comp in config.components:
        cid = comp.id
        dur = config.migration_duration.get(cid)
        if dur is None:
            errors.append(f"E70_MISSING_DURATION: {cid}")
        elif not isinstance(dur, (int, float)) or dur <= 0:
            errors.append(f"E74_INVALID_DURATION: {cid} ({dur})")
        else:
            durations[cid] = float(dur)

    if errors:
        return MigrationSchedule(feasible=False, errors=errors)

    # 2. Validate dependencies
    dep_map: Dict[str, List[str]] = {}
    known = {c.id for c in config.components}
    for comp in config.components:
        cid = comp.id
        deps = list(config.migration_dependencies.get(cid, []))
        if not deps:
            deps = list(config.implementation_dependencies.get(cid, []))
        for d in deps:
            if d not in known:
                errors.append(f"E72_UNKNOWN_DEPENDENCY: {cid} -> {d}")
        dep_map[cid] = deps

    if errors:
        return MigrationSchedule(feasible=False, errors=errors)

    # 3. Detect cycles
    WHITE, GRAY, BLACK = 0, 1, 2
    color = {c: WHITE for c in known}
    has_cycle = False

    def dfs(node: str):
        nonlocal has_cycle
        color[node] = GRAY
        for dep in dep_map.get(node, []):
            if color.get(dep, WHITE) == GRAY:
                has_cycle = True
                return
            if color.get(dep, WHITE) == WHITE:
                dfs(dep)
                if has_cycle:
                    return
        color[node] = BLACK

    for c in known:
        if color[c] == WHITE:
            dfs(c)
            if has_cycle:
                errors.append("E71_CYCLE: dependency cycle detected")
                break

    if errors:
        return MigrationSchedule(feasible=False, errors=errors)

    # 4. Validate resource capacity
    for cid, demands in config.resource_demand.items():
        for r, val in demands.items():
            cap = config.resource_capacity.get(r, 0.0)
            if val > cap:
                errors.append(f"E73_RESOURCE_OVERFLOW: {cid} needs {val} of {r} but capacity is {cap}")

    if errors:
        return MigrationSchedule(feasible=False, errors=errors)

    # 5. Compute priority
    priority_rank, unclassified_set = _compute_priority(config)

    # 6. Serial SGS
    scheduled: Dict[str, ScheduledTask] = {}
    used: Dict[str, float] = {r: 0.0 for r in config.resource_capacity}
    time = 0.0
    remaining = set(known)

    while remaining:
        # Ready: all deps in scheduled
        ready = {c for c in remaining if all(d in scheduled for d in dep_map[c])}
        if not ready:
            errors.append("E71_CYCLE: deadlock (no ready tasks)")
            return MigrationSchedule(feasible=False, errors=errors)

        # Pick highest priority (lowest rank number)
        ready_sorted = sorted(ready, key=lambda c: (priority_rank[c], c))
        chosen = ready_sorted[0]

        # Check resources
        demands = config.resource_demand.get(chosen, {})
        can_start = all(
            used.get(r, 0.0) + val <= config.resource_capacity.get(r, 0.0)
            for r, val in demands.items()
        )

        if can_start:
            # Start no earlier than the latest dependency end time
            dep_end = max(
                (scheduled[d].end_time for d in dep_map[chosen] if d in scheduled),
                default=0.0,
            )
            start = max(time, dep_end)
            end = start + durations[chosen]
            bucket = "unclassified" if chosen in unclassified_set else "ranked"
            scheduled[chosen] = ScheduledTask(
                component_id=chosen,
                priority_rank=priority_rank[chosen],
                priority_bucket=bucket,
                start_time=start,
                end_time=end,
                resources=dict(demands),
            )
            for r, val in demands.items():
                used[r] = used.get(r, 0.0) + val
            remaining.discard(chosen)
        else:
            # Advance time to next release
            active = [t.end_time for t in scheduled.values() if t.end_time > time]
            if not active:
                errors.append(f"E73_RESOURCE_OVERFLOW: cannot schedule {chosen} at any time")
                return MigrationSchedule(feasible=False, errors=errors)
            next_time = min(active)
            # Release resources of tasks ending at next_time
            for c, t in list(scheduled.items()):
                if abs(t.end_time - next_time) < 1e-9:
                    for r, val in t.resources.items():
                        used[r] = used.get(r, 0.0) - val
            time = next_time

    makespan = max((t.end_time for t in scheduled.values()), default=0.0)

    return MigrationSchedule(
        feasible=True,
        tasks=sorted(scheduled.values(), key=lambda t: (t.start_time, t.priority_rank)),
        errors=[],
        makespan=makespan,
        unclassified=sorted(unclassified_set),
    )
