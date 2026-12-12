# Temporal Correlation Specification — CryptoDiversity v0.7.0

**Version:** 1.0 (V7-01)
**Status:** Approved — implementation may begin after review
**Supersedes:** none (extends v0.5.0 overlapping correlation model)
**Date:** 2026-12-12
**DOI (v0.7.0):** 10.5281/zenodo.25116899

---

## 1. Purpose and scope

This document specifies **temporal correlation** for CryptoDiversity v0.7.0: a deterministic, declared model of time-varying membership in correlation groups.

The central question:

> Can time-varying dependency correlation reveal resilience losses that static correlation models cannot capture?

The specification defines:

- a configuration schema for time-indexed correlation groups;
- semantics for membership at a point in time;
- a coverage metric over time;
- a deterministic change-point detector;
- validation rules and error codes;
- non-claims and open questions.

The specification does **not** define:

- probabilities, hazard rates, or failure distributions;
- automatic inference of dependencies from data;
- stochastic fault simulation;
- modifications to HHI, Impact, Exposure, or `Impact_corr` as defined in v0.1.0–v0.6.0.

---

## 2. What temporal correlation is — and is not

### Is

- A deterministic declaration of **which correlation groups are active at which times**.
- A query mechanism: "given t, which groups are active, and which components do they affect?"
- A coverage metric: "at time t, what fraction of components is affected by at least one active group?"
- A change-point detector: "at which times does the set of active groups change?"

### Is not

- A claim about the likelihood of any dependency failing.
- A claim about when any component will fail.
- An inference of correlation from observed data.
- A continuous-time stochastic process.
- A replacement for v0.4.0 or v0.5.0 correlation models — it extends them.

The v0.5.0 semantics of overlapping correlation remain authoritative. Temporal correlation only adds a time axis to group membership; it does not alter what "correlation group" means.

---

## 3. Configuration schema

### 3.1 CorrelationInterval

```python
@dataclass(frozen=True)
class CorrelationInterval:
    group_id: str
    start: float      # inclusive
    end: float        # exclusive
    affected: Tuple[str, ...]   # component ids; same semantics as v0.5.0 group
```

An interval [start, end) is active for any t such that start <= t < end.

Multiple intervals MAY reference the same group_id, provided they do not overlap.

3.2 Configuration additions

```python
@dataclass
class Configuration:
    ...
    temporal_horizon: Tuple[float, float]   # (t_min, t_max); required if correlation_intervals present
    time_unit: str                          # e.g. "days", "steps"; informational, not enforced
    correlation_intervals: List[CorrelationInterval]   # default empty
```

3.3 Declared vs. inferred

All temporal membership is declared. The engine does not infer, extrapolate, or interpolate intervals. An interval that is not declared is not active.

---

4. Semantics

4.1 Domain

Let (t_min, t_max) = config.temporal_horizon.

· Required: t_min < t_max (E60).
· Queries are defined for t_min <= t < t_max.
· Queries at t < t_min or t >= t_max raise E63 (out-of-domain query).

Boundary behaviour:

· t = t_min: all intervals with start <= t_min and end > t_min are active.
· t = t_max - ε: all intervals with start <= t_max - ε and end > t_max - ε are active.
· t = t_max: not in domain; raises E63.

Half-open interval semantics are strict: an interval [s, e) is active iff s <= t < e.

4.2 Membership at t

```python
def groups_at(config: Configuration, t: float) -> List[str]:
    """Return group_ids active at time t, in deterministic order (sorted)."""
```

Deterministic ordering: sorted by group_id, then by start (should not happen if E62 holds).

The function returns group identifiers, not intervals. To retrieve affected components:

```python
def affected_at(config: Configuration, t: float) -> Set[str]:
    """Union of affected components across all groups active at t."""
```

If no groups are active at t, both return empty results — this is a valid state, not an error.

4.3 Coverage at t

```python
def coverage_at(config: Configuration, t: float) -> Union[float, str]:
    """Fraction of components affected by at least one active group at t."""
```

Definition (numerator, per user specification):

```
Coverage(t) = |{ c : ∃ g ∈ G(t), c affected by g }| / N
```

· Each component counted once, regardless of how many active groups affect it.
· N = total number of components in config.components.
· If N == 0, returns "not_evaluable" (string sentinel, same as v0.6.0 not_comparable convention).
· Otherwise returns a float in [0.0, 1.0].

This metric is distinct from v0.6.0's Coverage for quantum exposure. In v0.6.0, Coverage = N_comparable / N. In v0.7.0, Coverage(t) = N_affected(t) / N. They answer different questions:

· v0.6.0: "what fraction of components could be evaluated against a quantum resource estimate?"
· v0.7.0: "what fraction of components is affected by at least one active temporal correlation group at time t?"

The name is reused intentionally — both are "the fraction of N that satisfies a predicate". The predicate differs.

4.4 Change points

```python
def change_points(config: Configuration) -> List[float]:
    """Sorted list of times t in [t_min, t_max) where groups_at(t) differs from groups_at(t - ε)."""
```

Deterministic algorithm:

1. Collect all start and end values from config.correlation_intervals.
2. Clamp to [t_min, t_max): drop values < t_min or >= t_max for the boundary cases, but keep t_min if any interval starts at or before t_min and ends after t_min.
3. Sort the resulting set S = {t_min} ∪ {clamped starts} ∪ {clamped ends} in ascending order.
4. Return S \ {t_min} if no interval is active at t_min, otherwise return S.

Simpler formulation: change_points = sorted list of all max(start, t_min) and min(end, t_max) where the value is strictly greater than t_min and strictly less than t_max, plus t_min itself if any group is active at t_min.

Complexity: O(k log k) where k = number of intervals.

4.5 Failure propagation — unchanged from v0.5.0

Temporal correlation does not alter failure propagation semantics. Deactivating or activating a group changes which components are affected at t, but does not propagate failures across groups. When multiple groups are active, the affected set is the union of their affected components, without duplication — exactly as in v0.5.0.

Explicit non-claim: overlapping membership across groups at a given t does not imply that a failure in one group propagates to another.

---

5. Validation rules

New error codes:

Code Condition Severity
E60 t_min >= t_max in temporal_horizon error
E61 start == end in any CorrelationInterval error
E62 Two intervals with the same group_id overlap error
E63 Query time t outside [t_min, t_max) error (at query time)
E64 correlation_intervals present but temporal_horizon missing error

Additional constraints (defensive):

· start and end MUST be finite (no NaN, no ±inf).
· affected MUST be a non-empty tuple of component ids that exist in config.components.
· group_id MUST be a non-empty string.

Existing validation (E01–E53) is unchanged. E60–E64 are additive; they do not renumber or alter any existing code.

5.1 Boundary cases at t_min and t_max

Case Behaviour
t = t_min, interval [t_min, x) with x > t_min active
t = t_min, interval [y, t_min) not active (end is exclusive; whole interval is before domain)
t = t_min, interval [y, t_min) with y < t_min not active
t = t_max - ε, interval [y, t_max) active
t = t_max, any interval raises E63
t = t_min - ε, any interval raises E63

5.2 Change-point edge cases

Case Behaviour
Interval starts before t_min, ends after t_min t_min is a change point (group becomes active at domain start)
Interval starts before t_min, ends before t_min no change point contribution
Interval starts after t_max, ends after t_max no change point contribution
Interval starts within domain, ends within domain both start and end are change points
Interval starts within domain, ends at t_max start is a change point; end is not (out of domain)

---

6. Non-claims

· Temporal correlation is a declared model. It does not claim that any group will fail, at any time, with any probability.
· A Coverage(t) of 1.0 means every component is affected by at least one active group at t — it does not mean every component will fail.
· A Coverage(t) of 0.0 means no component is affected by any active group at t — it does not mean the system is safe.
· Change points are configuration changes, not observed events.
· The v0.5.0 semantics of overlapping groups remain authoritative; temporal correlation only adds a time axis.

---

7. Open questions for V7-02

These are deferred to the schema and validation implementation step:

1. How should Configuration be extended — add fields directly, or introduce a TemporalConfiguration wrapper?
2. Should time_unit be an Enum or a free-form string?
3. Should affected_at and coverage_at be methods on Configuration or module-level functions in temporal.py?
4. Should change_points return t_min when no group is active at t_min? (Current spec: no.)
5. Should coverage_at return "not_evaluable" (string) or None? (Current spec: string, matching v0.6.0 convention.)
6. How should CLI flag --with-temporal interact with --with-quantum-exposure?

---

8. References

· CryptoDiversity v0.5.0 — Dependency Overlap Spec (docs/v0.5.0/dependency_overlap_spec.md)
· CryptoDiversity v0.6.0 — Quantum Horizon Spec (docs/v0.6.0/quantum_horizon_spec.md)
· CryptoDiversity v0.4.0 — Dependency Correlation Spec (docs/v0.4.0/dependency_correlation_spec.md)
· Herfindahl, O. C. (1950). Concentration in the steel industry. Columbia University Press.
· Baladi, S. (2026). CryptoDiversity: Cryptographic Assumption Concentration and Dependency Risk Analysis (Version 0.6.0). Zenodo. https://doi.org/10.5281/zenodo.25114780

---

End of V7-01 specification. Implementation (V7-02) may proceed only after this document is reviewed and approved.
