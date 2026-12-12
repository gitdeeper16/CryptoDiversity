# Migration Scheduling Specification — CryptoDiversity v0.8.0

**Version:** 1.0 (V8-01)
**Status:** Approved — implementation may begin after review
**Supersedes:** none (extends v0.1.0–v0.7.0)
**Date:** 2026-12-12
**DOI (v0.8.0):** reserved — pending Zenodo upload

---

## 1. Motivation

v0.1.0–v0.7.0 measure cryptographic dependency risk. They do not tell an analyst *what to migrate first* or *when*, given operational constraints. v0.8.0 introduces **schedule generation**: a deterministic, declared model that produces a migration schedule from measured risk and declared operational inputs.

The schedule answers four questions:

1. Which components should be migrated first? (`priority_ranking`)
2. When does each migration start? (`start_time`)
3. When does it end? (`end_time`)
4. Which resources does it consume? (`resource_allocation`)

---

## 2. Research Question

> Given measured cryptographic dependency risk and declared operational constraints, can a deterministic schedule be produced that respects dependencies and resource capacities, without inferring any input?

A critical distinction:

> **Priority ≠ scheduled order.** A component may have high priority but cannot be scheduled until its dependencies complete and resources are available. This is not a contradiction — it is a result that must be reported.

---

## 3. Scope and Non-claims

### In scope

- Priority ranking from measured metrics (lexicographic).
- Dependency-constrained scheduling (declared `migration_dependencies` + fallback to `implementation_dependencies`).
- Multi-dimensional resource constraints (declared `demand` ≤ declared `capacity`).
- Serial Schedule Generation Scheme (SGS) as the deterministic algorithm.
- Deterministic tie-breaking.
- Infeasible-schedule detection and reporting.
- A new `MigrationSchedule` result in `Report`.

### Out of scope (non-claims)

- **No actual migration.** The schedule is a plan, not an execution.
- **No invented durations.** Durations must be declared; missing durations are not inferred.
- **No invented resources.** Resource demands must be declared.
- **No automatic priority from `not_comparable`.** A component with `Quantum_Resource_Exposure = not_comparable` is placed in `unclassified`, not assigned a low priority.
- **No automatic priority from `Impact_corr`.** High `Impact_corr_max` does not by itself imply high priority without a declared decision rule.
- **No probabilities.** The schedule is deterministic.
- **No hardware timeline.** Dates are scheduling units, not calendar dates.
- **No transitive closure.** Dependencies are not transitively closed; only declared edges are used.

---

## 4. Scheduling Inputs

All inputs are **declared**. The engine does not infer, extrapolate, or interpolate.

### 4.1 Configuration additions

```python
@dataclass
class Configuration:
    ...
    migration_dependencies: Dict[str, List[str]] = field(default_factory=dict)
    migration_duration: Dict[str, float] = field(default_factory=dict)
    resource_capacity: Dict[str, float] = field(default_factory=dict)
    resource_demand: Dict[str, Dict[str, float]] = field(default_factory=dict)
```

· migration_dependencies[c]: list of component ids that must complete before c starts.
· migration_duration[c]: positive float (scheduling units). Required for every component in the schedule.
· resource_capacity[r]: total available capacity for resource r.
· resource_demand[c][r]: demand of component c for resource r.

4.2 Declared vs. inferred

· A component without migration_duration cannot be scheduled. The engine reports E70_MISSING_DURATION.
· A component without resource_demand consumes zero resources (declared implicitly as empty dict).
· A resource without resource_capacity cannot be over-consumed (capacity treated as infinity only if no demand references it).

---

5. Priority Model

5.1 Lexicographic ranking

Priority is determined by a lexicographic comparison of three metrics, in this order:

1. Impact_corr_max (v0.4.0/v0.5.0) — higher is higher priority.
2. Quantum_Resource_Exposure (v0.6.0) — within_budget (1.0) is higher priority than exceeds_budget (0.0). not_comparable is not assigned a value (see §5.2).
3. Coverage (v0.6.0) — higher is higher priority.

If all three are equal, the tie is broken by component_id (lexicographic ascending).

5.2 not_comparable handling

A component whose Quantum_Resource_Exposure is not_comparable is placed in the unclassified bucket. It is not assigned a low priority.

Within unclassified, ranking falls back to Impact_corr_max then Coverage then component_id.

unclassified is reported separately in the schedule. It is not merged into the ranked list.

5.3 Why lexicographic

· Deterministic.
· Explainable: a reader can verify the ordering without weights.
· Unit-free: no normalization required.
· Composable: additional metrics can be appended in future releases.

---

6. Dependency Constraints

6.1 Declared edges only

A component c cannot start before every d in migration_dependencies[c] has completed (end_time[d] <= start_time[c]).

If migration_dependencies[c] is empty, the engine falls back to implementation_dependencies[c] from v0.2.0-beta, only if the latter is present.

If neither is present, c has no dependency constraints.

6.2 No transitive closure

The engine uses only declared edges. If a → b and b → c are declared, a → c is not added.

This matches the v0.5.0 decision on correlation groups: sharing a member does not propagate.

6.3 Cycle detection

A declared dependency graph with a cycle is infeasible. The engine reports E71_CYCLE and produces no schedule.

6.4 Unknown dependency

A declared dependency on a component id not present in config.components is invalid. The engine reports E72_UNKNOWN_DEPENDENCY.

---

7. Resource Constraints

7.1 Multi-dimensional demand

At any time t, the sum of resource_demand[c][r] for all active c must not exceed resource_capacity[r].

If a demand references a resource with no declared capacity, that resource is treated as having capacity 0 — no component can consume it (E73_RESOURCE_OVERFLOW at validation time).

7.2 Declared demand only

The engine does not infer demand. A component with no declared demand consumes zero of every resource.

7.3 Non-negative constraints

· migration_duration[c] > 0 (E74_INVALID_DURATION).
· resource_capacity[r] >= 0.
· resource_demand[c][r] >= 0.

---

8. Schedule Generation

8.1 Algorithm — Serial SGS

```
Inputs: components, durations, demands, capacities, dependencies, priority_rank
Outputs: start_time[c], end_time[c], resource_allocation[c]

1. ready = { c : migration_dependencies[c] is empty }
2. scheduled = {}
3. t = 0
4. while ready is not empty:
     pick c = argmax(priority_rank[c]) over ready   # lexicographic
     if resources available for c at t:
         start_time[c] = t
         end_time[c] = t + duration[c]
         allocate demands
         scheduled[c] = (start, end)
         t = min(end_time of scheduled not yet released)  # event-driven advance
     else:
         advance t to the next release event
     update ready = { c : all deps in scheduled and c not in scheduled }
5. if scheduled != all components:
     report infeasible
```

8.2 Determinism

· Ties in priority are broken by component_id (ascending).
· Resource availability is checked at the current time t.
· Event-driven time advance ensures no component is scheduled before dependencies complete.

8.3 Complexity

Serial SGS is O(n² log n) for n components in the worst case (each iteration scans ready set and resource state). Acceptable for N ≤ 100.

---

9. Deterministic Tie-breaking

If two components have identical (Impact_corr_max, Quantum_Exposure, Coverage), they are ordered by component_id ascending. This is deterministic and reproducible.

No hash-based ordering, no random tie-breaking, no time-based tie-breaking.

---

10. Infeasible Scheduling

The schedule is infeasible if any of:

1. E70_MISSING_DURATION: a component has no migration_duration.
2. E71_CYCLE: dependency graph has a cycle.
3. E72_UNKNOWN_DEPENDENCY: a dependency references an unknown component.
4. E73_RESOURCE_OVERFLOW: a component's demand for a resource exceeds that resource's capacity.
5. E74_INVALID_DURATION: migration_duration[c] <= 0.
6. Deadlock: no component is ready and no time advance is possible (should not occur if E71 is caught first, but is checked defensively).

On infeasibility:

· The engine produces a MigrationSchedule with feasible = False.
· The errors list is populated.
· No partial schedule is returned as if complete.

---

11. Report Structure

```python
@dataclass
class ScheduledTask:
    component_id: str
    priority_rank: int          # 0 = highest
    priority_bucket: str        # "ranked" | "unclassified"
    start_time: float
    end_time: float
    resources: Dict[str, float]

@dataclass
class MigrationSchedule:
    feasible: bool
    tasks: List[ScheduledTask]
    errors: List[str]
    makespan: float             # max(end_time)
    unclassified: List[str]     # component ids not ranked
```

MigrationSchedule is attached to Report as report.migration_schedule when analyze(..., with_schedule=True).

11.1 Report integration

report_to_dict(report) includes:

```json
"migration_schedule": {
  "feasible": true,
  "makespan": 12.0,
  "tasks": [
    {"component_id": "c1", "priority_rank": 0, "priority_bucket": "ranked",
     "start_time": 0.0, "end_time": 3.0, "resources": {"engineers": 1.0}},
    ...
  ],
  "unclassified": ["c4"],
  "errors": []
}
```

Or null if with_schedule=False or infeasible (with errors populated).

---

12. Validation

New error codes:

Code Condition
E70 migration_duration[c] missing or <= 0
E71 Dependency cycle detected
E72 Dependency references unknown component
E73 resource_demand[c][r] > resource_capacity[r]
E74 migration_duration[c] is not a positive number

Existing E01–E64 are unchanged. E70–E74 are additive.

---

13. Experiments (V8-01)

Four scenarios:

Scenario Description
A No dependencies, no resource limits — pure priority order
B Linear chain dependency (c1 → c2 → c3) — serial
C Resource bottleneck (capacity = 1, demand = 1 each) — sequential within capacity
D Infeasible case (cycle) — expected feasible = False

Expected results (to be confirmed in V8-05):

· A: makespan = sum of durations; schedule follows priority order.
· B: makespan = sum; schedule follows chain order.
· C: makespan >= sum of durations (some waits due to capacity).
· D: feasible = False, errors contains E71.

---

14. Acceptance Criteria

V8-01 is accepted when:

1. This document is written and reviewed.
2. All 14 sections are populated.
3. Open questions are listed (if any) for V8-02.

V8-02 may begin only after V8-01 is approved.

---

15. Open Questions for V8-02

1. Should migration_dependencies allow references to component ids that are not in config.components but are marked as "external"? (Current: E72 rejects them.)
2. Should resource_capacity be allowed to be infinite (omitted)? (Current: capacity 0 if demand references it.)
3. Should the schedule support multi-resource parallelism (one component uses multiple resources simultaneously)? (Current: yes, resources is a dict.)
4. Should there be a "deadline" input that makes the schedule infeasible if makespan > deadline? (Current: no.)
5. Should the priority model support a user-defined tiebreaker? (Current: component_id only.)

---

16. References

· CryptoDiversity v0.4.0 — Dependency Correlation Spec (docs/v0.4.0/dependency_correlation_spec.md)
· CryptoDiversity v0.5.0 — Dependency Overlap Spec (docs/v0.5.0/dependency_overlap_spec.md)
· CryptoDiversity v0.6.0 — Quantum Horizon Spec (docs/v0.6.0/quantum_horizon_spec.md)
· CryptoDiversity v0.7.0 — Temporal Correlation Spec (docs/v0.7.0/temporal_correlation_spec.md)
· Kolisch, R. (1996). Serial and parallel resource-constrained project scheduling methods revisited. European Journal of Operational Research, 90(2), 320–333.
· Baladi, S. (2026). CryptoDiversity: Cryptographic Assumption Concentration and Dependency Risk Analysis (Version 0.7.0). Zenodo. https://doi.org/10.5281/zenodo.25116899

---

End of V8-01 specification. Implementation (V8-02) may proceed only after this document is reviewed and approved.
