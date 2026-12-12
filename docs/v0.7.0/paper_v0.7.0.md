# CryptoDiversity v0.7.0: Temporal Correlation

**Author:** Samir Baladi
**Affiliation:** Ronin Institute / Rite of Renaissance
**ORCID:** 0009-0003-8903-0029
**Date:** 2026-12-12
**DOI (v0.7.0):** 10.5281/zenodo.25116899
**License:** CC BY 4.0
**Code license:** MIT

---

## Abstract

CryptoDiversity v0.7.0 introduces **temporal correlation**: a deterministic, declared model of time-varying membership in correlation groups. The central question is whether time-varying dependency correlation can reveal resilience losses that static correlation models cannot capture.

The model extends v0.5.0 overlapping correlation with a time axis. Each correlation group has a declared validity interval `[start, end)`. At any time `t` within a declared horizon `[t_min, t_max)`, the set of active groups is determined deterministically. Two new metrics are introduced:

- **`Coverage(t)`**: the fraction of components affected by at least one active group at time `t`.
- **`change_points()`**: the sorted list of times at which group membership changes.

Four scenarios (A/B/C/D) are used to isolate measurement properties. Results are deterministic and scenario-bounded; they do not claim breakability, a hardware timeline, or probability.

---

## 1. Introduction

### 1.1 Motivation

v0.1.0 through v0.6.0 treated correlation as static. A group either exists or does not. In practice, dependency correlation is often time-varying: a shared library may be introduced at a certain date, a cryptographic algorithm may be deprecated at another, and a configuration may overlap multiple failure units only during a migration window.

v0.7.0 asks: **can time-varying dependency correlation reveal resilience losses that static correlation models cannot capture?**

### 1.2 What this release is — and is not

**Is:**

- a deterministic declaration of which correlation groups are active at which times;
- a query mechanism (`groups_at`, `affected_at`, `coverage_at`);
- a change-point detector (`change_points`).

**Is not:**

- a probability model or hazard rate model;
- an automatic inference of correlation from data;
- a stochastic simulation;
- a replacement for v0.4.0 or v0.5.0 — it extends them.

### 1.3 Contributions

1. A configuration schema for time-indexed correlation groups (`CorrelationInterval`).
2. Formal semantics for membership, affected components, and coverage at a point in time.
3. A deterministic change-point detector.
4. Validation rules (E60–E64) and query-time domain enforcement (E63).
5. Four controlled scenarios (A/B/C/D) demonstrating measurement properties.
6. Full implementation, tests, and integration with Report and CLI.

---

## 2. Model

### 2.1 CorrelationInterval

A `CorrelationInterval` is declared as:

```

(group_id, start, end, affected)

```

where `[start, end)` is the half-open active window, and `affected` is a tuple of component ids — identical in semantics to v0.5.0 group members.

### 2.2 Configuration additions

```

temporal_horizon: (t_min, t_max)
time_unit: string (informational)
correlation_intervals: List[CorrelationInterval]

```

Multiple intervals MAY reference the same `group_id`, provided they do not overlap (E62).

### 2.3 Domain

Queries are defined for `t_min <= t < t_max`. Queries outside this range raise E63.

Half-open interval semantics are strict: an interval `[s, e)` is active iff `s <= t < e`.

### 2.4 Membership

`groups_at(config, t)` returns the sorted list of active `group_id`s at `t`.

`affected_at(config, t)` returns the union of affected components across all active groups at `t`, without duplication.

### 2.5 Coverage

```

Coverage(t) = |{ c : ∃ g ∈ G(t), c affected by g }| / N

```

where `N` is the total number of components. Each component is counted once, regardless of how many active groups affect it. If `N = 0`, `Coverage(t) = "not_evaluable"`.

**Note**: `Coverage(t)` in v0.7.0 is distinct from v0.6.0's `Coverage` (which is `N_comparable / N`). The name is reused intentionally; the predicate differs.

### 2.6 Change points

`change_points(config)` returns the sorted list of times in `[t_min, t_max)` at which `groups_at(t)` differs from `groups_at(t - ε)`.

Algorithm:
1. Collect all `start` and `end` values from intervals.
2. Clamp to `[t_min, t_max)`.
3. Sort the set.
4. Include `t_min` only if some group is active at `t_min`.

Complexity: O(k log k) where `k` is the number of intervals.

### 2.7 Failure propagation

Temporal correlation does **not** alter failure propagation semantics. Activating or deactivating a group changes which components are affected at `t`, but does not propagate failures across groups. When multiple groups are active, the affected set is the union of their affected components.

---

## 3. Validation

| Code | Condition |
|------|-----------|
| **E60** | `t_min >= t_max` |
| **E61** | `start == end` in a CorrelationInterval |
| **E62** | Two intervals with the same `group_id` overlap |
| **E63** | Query time outside `[t_min, t_max)` |
| **E64** | `correlation_intervals` present but `temporal_horizon` missing |

E61, E62, E64 are enforced at load time (in `load_config`). E60 is enforced by `validate_temporal`. E63 is enforced at query time (in `temporal.py`).

---

## 4. Scenarios

Four scenarios are used to isolate measurement properties:

### Scenario A — one group, full horizon

```

g1: [0, 10) → c1, c2

```

- change_points: `[0.0]`
- coverage: 0.666 constant

No membership change.

### Scenario B — two groups, partial overlap

```

g1: [0, 6) → c1, c2
g2: [4, 10) → c2, c3

```

- change_points: `[0.0, 4.0, 6.0]`
- coverage: `0.666 → 1.0 → 0.666`

Partial overlap reveals a coverage peak that static models cannot represent.

### Scenario C — two groups, disjoint

```

g1: [0, 5) → c1, c2
g2: [5, 10) → c3

```

- change_points: `[0.0, 5.0]`
- coverage: `0.666 → 0.333`

Full membership change, with coverage drop.

### Scenario D — one group starts after t_min

```

g1: [3, 8) → c1, c2, c3

```

- change_points: `[3.0, 8.0]`
- coverage: `1.0 → 0.0`

`t_min` (0.0) is NOT a change point because no group is active there. Coverage rises to 1.0 at t=3 and drops to 0.0 at t=8.

---

## 5. Non-claims

- Temporal correlation is a **declared model**. It does not claim that any group will fail, at any time, with any probability.
- `Coverage(t) = 1.0` means every component is affected by at least one active group at `t` — not that every component will fail.
- `Coverage(t) = 0.0` means no component is affected by any active group at `t` — not that the system is safe.
- Change points are **configuration changes**, not observed events.
- The v0.5.0 semantics of overlapping groups remain authoritative.

---

## 6. Implementation

- `src/cryptodiversity/temporal.py`: query functions
- `src/cryptodiversity/config.py`: `CorrelationInterval`, `temporal_horizon`, `time_unit`, `correlation_intervals`
- `src/cryptodiversity/validate.py`: `validate_temporal` (E60)
- `src/cryptodiversity/report.py`: `TemporalResult`, `compute_temporal`
- `src/cryptodiversity/cli.py`: `--with-temporal`

Tests:
- `tests/test_temporal_validation.py` (12 tests)
- `tests/test_temporal_metrics.py` (13 tests)
- `tests/test_cli_temporal.py` (3 tests)

Total new tests: 28. Existing tests (v0.1.0–v0.6.0) unchanged.

---

## 7. Open questions for v0.8.0

1. Should `excess_ratio` (graded margin) be reintroduced?
2. Should temporal correlation propagate through multiple time steps (stateful transitions)?
3. Should `change_points` be exposed as an event stream?
4. Should CLI support `--temporal-at t=T` for single-point queries?

---

## 8. References

- Baladi, S. (2026). CryptoDiversity: Cryptographic Assumption Concentration and Dependency Risk Analysis (Version 0.6.0). Zenodo. https://doi.org/10.5281/zenodo.25114780
- CryptoDiversity v0.5.0 — Dependency Overlap Spec (`docs/v0.5.0/dependency_overlap_spec.md`)
- CryptoDiversity v0.6.0 — Quantum Horizon Spec (`docs/v0.6.0/quantum_horizon_spec.md`)
- Herfindahl, O. C. (1950). Concentration in the steel industry. Columbia University Press.
- Stirling, A. (2007). A general framework for analysing diversity in science, technology and society. Journal of the Royal Society Interface, 4(15), 707–719.

---

**End of paper v0.7.0.**
