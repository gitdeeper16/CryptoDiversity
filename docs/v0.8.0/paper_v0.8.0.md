# CryptoDiversity v0.8.0: Migration Scheduling

**Author:** Samir Baladi
**Affiliation:** Ronin Institute / Rite of Renaissance
**ORCID:** 0009-0003-8903-0029
**Date:** 2026-12-12
**DOI (v0.8.0):** 10.5281/zenodo.25122296
**License:** CC BY 4.0
**Code license:** MIT

---

## Abstract

CryptoDiversity v0.8.0 introduces **migration scheduling**: a deterministic, declared model that produces a migration schedule from measured cryptographic dependency risk and declared operational inputs.

The schedule answers four questions:

1. Which components should be migrated first? (`priority_ranking`)
2. When does each migration start? (`start_time`)
3. When does it end? (`end_time`)
4. Which resources does it consume? (`resource_allocation`)

A critical distinction is maintained throughout: **priority ≠ scheduled order.** A component may have high priority but cannot be scheduled until its dependencies complete and resources are available. This is not a contradiction — it is a result that must be reported.

The schedule is generated via Serial Schedule Generation Scheme (SGS), a standard algorithm from Resource-Constrained Project Scheduling (RCPSP). Four scenarios (A/B/C/D) isolate the algorithm's behavior under different constraint regimes. Results are deterministic and scenario-bounded.

---

## 1. Introduction

### 1.1 Motivation

v0.1.0 through v0.7.0 measure cryptographic dependency risk. They do not tell an analyst *what to migrate first* or *when*, given operational constraints. A risk score without a schedule is incomplete: it says which components are risky but not which migration to perform first under limited resources.

v0.8.0 closes this gap by producing a deterministic migration schedule from measured risk and declared operational inputs.

### 1.2 What this release is — and is not

**Is:**

- A deterministic schedule generation algorithm (Serial SGS).
- Priority ranking from measured metrics (lexicographic).
- Dependency-constrained scheduling (declared + fallback).
- Multi-dimensional resource constraints (demand ≤ capacity).
- Deterministic tie-breaking.

**Is not:**

- An actual migration. The schedule is a plan, not an execution.
- A probability model. The schedule is deterministic.
- An inference of durations or resources. All inputs are declared.
- An automatic priority assignment from `not_comparable` or `Impact_corr`. Without a declared rule, no priority is assigned.
- A CRQC timeline forecast.

### 1.3 Contributions

1. A configuration schema for migration scheduling inputs.
2. A lexicographic priority model.
3. A Serial SGS algorithm for deterministic schedule generation.
4. Deterministic tie-breaking.
5. Validation rules (E70–E74).
6. Four controlled scenarios (A/B/C/D).
7. Full implementation, tests, and integration with Report and CLI.

---

## 2. Model

### 2.1 Configuration additions

```python
migration_dependencies: Dict[str, List[str]]
migration_duration: Dict[str, float]
resource_capacity: Dict[str, float]
resource_demand: Dict[str, Dict[str, float]]
```

· migration_dependencies[c]: list of component ids that must complete before c starts.
· migration_duration[c]: positive float (scheduling units).
· resource_capacity[r]: total available capacity for resource r.
· resource_demand[c][r]: demand of component c for resource r.

2.2 Priority model

Priority is determined by a lexicographic comparison of three metrics:

1. Impact_corr_max (v0.4.0/v0.5.0) — higher is higher priority.
2. Quantum_Resource_Exposure (v0.6.0) — within_budget (1.0) is higher priority than exceeds_budget (0.0).
3. Coverage (v0.6.0) — higher is higher priority.

If all three are equal, the tie is broken by component_id (lexicographic ascending).

A component with not_comparable Quantum exposure is placed in the unclassified bucket. It is not assigned a low priority.

2.3 Dependency constraints

A component c cannot start before every d in migration_dependencies[c] has completed. If migration_dependencies[c] is empty, the engine falls back to implementation_dependencies[c] from v0.2.0-beta.

No transitive closure is applied.

2.4 Resource constraints

At any time t, the sum of resource_demand[c][r] for all active c must not exceed resource_capacity[r].

2.5 Schedule generation — Serial SGS

```
1. ready = { c : migration_dependencies[c] is empty }
2. scheduled = {}
3. t = 0
4. while ready is not empty:
     pick c = argmax(priority_rank[c]) over ready
     if resources available for c at t:
         start_time[c] = max(t, max(end_time[d] for d in deps))
         end_time[c] = start + duration[c]
         allocate demands
         scheduled[c] = (start, end)
     else:
         advance t to the next release event
     update ready = { c : all deps in scheduled and c not in scheduled }
```

2.6 Infeasible scheduling

The schedule is infeasible if any of:

1. E70_MISSING_DURATION: a component has no migration_duration.
2. E71_CYCLE: dependency graph has a cycle.
3. E72_UNKNOWN_DEPENDENCY: a dependency references an unknown component.
4. E73_RESOURCE_OVERFLOW: a component's demand exceeds capacity.
5. E74_INVALID_DURATION: migration_duration[c] <= 0.
6. Deadlock: no component ready and no time advance possible.

On infeasibility, the engine produces MigrationSchedule with feasible = False and a populated errors list. No partial schedule is returned as complete.

---

3. Validation

Code Condition
E70 migration_duration[c] missing or <= 0
E71 Dependency cycle detected
E72 Dependency references unknown component
E73 resource_demand[c][r] > resource_capacity[r]
E74 migration_duration[c] is not a positive number

Existing E01–E64 are unchanged. E70–E74 are additive.

---

4. Scenarios

Four scenarios isolate the algorithm's behavior:

Scenario A — no dependencies, no resource limits

Three components, no dependencies, no resource constraints:

```
c1: 2.0, c2: 3.0, c3: 1.0
```

· feasible = True
· makespan = 3.0 (max duration)
· All three tasks start at 0.0 (parallel)

Scenario B — linear chain

Three components, chained c1 → c2 → c3:

```
c1: 1.0, c2: 1.0, c3: 1.0
```

· feasible = True
· makespan = 3.0 (serial: 1 + 1 + 1)
· Tasks: c1 [0,1], c2 [1,2], c3 [2,3]

Scenario C — resource bottleneck

Three components, capacity = 1, demand = 1 each:

· feasible = True
· makespan = 3.0 (serial due to resource)
· Tasks: c1 [0,1], c2 [1,2], c3 [2,3]

Scenario D — cycle

Two components, c1 → c2 and c2 → c1:

· feasible = False
· errors = ["E71_CYCLE: dependency cycle detected"]

---

5. Non-claims

· No actual migration. The schedule is a plan, not an execution.
· No invented durations. Durations must be declared; missing durations are not inferred.
· No invented resources. Resource demands must be declared.
· No automatic priority from not_comparable. A component with Quantum_Resource_Exposure = not_comparable is placed in unclassified, not assigned a low priority.
· No automatic priority from Impact_corr. High Impact_corr_max does not by itself imply high priority without a declared decision rule.
· No probabilities. The schedule is deterministic.
· No hardware timeline. Dates are scheduling units, not calendar dates.
· No transitive closure. Dependencies are not transitively closed; only declared edges are used.

---

6. Implementation

· src/cryptodiversity/scheduling.py: MigrationSchedule, ScheduledTask, compute_schedule (Serial SGS)
· src/cryptodiversity/config.py: four new fields
· src/cryptodiversity/validate.py: validate_scheduling (E70–E74)
· src/cryptodiversity/report.py: MigrationSchedule field in Report, analyze(with_schedule=False)
· src/cryptodiversity/cli.py: --with-schedule

Tests:

· tests/test_scheduling_validation.py (8 tests)
· tests/test_scheduling_metrics.py (8 tests)
· tests/test_cli_scheduling.py (4 tests)

Total new tests: 20. Existing tests (v0.1.0–v0.7.0) unchanged.

---

7. Open questions for v0.9.0

1. Should migration_dependencies allow references to component ids that are not in config.components but are marked as "external"?
2. Should resource_capacity be allowed to be infinite (omitted)?
3. Should the schedule support multi-resource parallelism (one component uses multiple resources simultaneously)?
4. Should there be a "deadline" input that makes the schedule infeasible if makespan > deadline?
5. Should the priority model support a user-defined tiebreaker?
6. Should the schedule support "what-if" analysis (e.g., add a resource, how does makespan change)?

---

8. References

· CryptoDiversity v0.2.0-beta — Dependency-Aware Resilience Spec (docs/v0.2.0/dependency_aware_resilience_spec.md)
· CryptoDiversity v0.4.0 — Dependency Correlation Spec (docs/v0.4.0/dependency_correlation_spec.md)
· CryptoDiversity v0.5.0 — Dependency Overlap Spec (docs/v0.5.0/dependency_overlap_spec.md)
· CryptoDiversity v0.6.0 — Quantum Horizon Spec (docs/v0.6.0/quantum_horizon_spec.md)
· CryptoDiversity v0.7.0 — Temporal Correlation Spec (docs/v0.7.0/temporal_correlation_spec.md)
· Kolisch, R. (1996). Serial and parallel resource-constrained project scheduling methods revisited. European Journal of Operational Research, 90(2), 320–333.
· Baladi, S. (2026). CryptoDiversity: Cryptographic Assumption Concentration and Dependency Risk Analysis (Version 0.7.0). Zenodo. https://doi.org/10.5281/zenodo.25116899

---

End of paper v0.8.0.
