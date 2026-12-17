# CryptoDiversity v0.3.0 — Dependency Uncertainty Specification

**Feature:** Bounded resilience under partial dependency knowledge
**Version:** v0.3.0 (specification)
**Status:** Draft specification
**Date:** 2026-12-11
**Author:** Samir Baladi

---

## 1. Motivation and scope

### 1.1 What beta showed

CryptoDiversity v0.2.0-beta represents *declared* dependencies between
implementations and computes `Impact_B+(d)` for a failure scenario
`d`. It treats the declared list as complete: if a dependency is not
listed, the model assumes it does not exist.

This is a useful simplification for a first dependency-aware version.
It is not a statement about the real world. A dependency that is not
declared may exist and may matter. The model cannot see it.

v0.3.0 addresses the gap between *declared* and *possible*. It does
not discover dependencies. It does not guess. It lets the analyst
declare a second list — dependencies that *may* exist — and it
computes two bounds:

- `Impact_min`: impact computed with declared dependencies only.
- `Impact_max`: impact computed with declared plus possible
  dependencies, assigned to specific implementations.

The two bounds bracket the impact under the analyst's declared
knowledge. They do not bracket the impact in the real world.

### 1.2 The three knowledge states

v0.3.0 distinguishes three states of knowledge about a dependency:

1. **Declared.** The analyst states that the dependency exists.
   It enters `Impact_min` and `Impact_max`.
2. **Possible.** The analyst states that the dependency may exist.
   It enters `Impact_max` only.
3. **Unknown.** The analyst has no information. The model does not
   represent it and does not bound it.

The third state is explicitly outside the model. The absence of a
possible dependency is not evidence of its absence. The bounds in
v0.3.0 quantify uncertainty within the *possible* set the analyst has
declared. They do not quantify ignorance about what has not been
considered.

### 1.3 Research question

> When dependencies are partially declared and partially possible,
> can the model compute bounds on `Impact_B+` that reflect the
> analyst's declared uncertainty, without introducing probabilities
> or weights?

The answer is yes, and the bounds are deterministic: `Impact_min`
under declared-only, `Impact_max` under declared-plus-possible.

### 1.4 What v0.3.0 does not do

- It does not discover dependencies.
- It does not assign probabilities or weights to possible
  dependencies.
- It does not guarantee security independence.
- It does not bound the impact of unknown dependencies.
- It does not combine `Impact_min` and `Impact_max` into a single
  number.

---

## 2. Data model

### 2.1 `dependency_uncertainty`

At the **top level** of the configuration, an optional mapping:

```json
{
  "dependency_uncertainty": {
    "Lib-A": {
      "declared": ["common-crypto-core"],
      "possible": ["shared-runtime", "shared-compiler"]
    },
    "Lib-B": {
      "declared": ["common-crypto-core"],
      "possible": ["shared-runtime"]
    },
    "Lib-C": {
      "declared": [],
      "possible": []
    }
  }
}
```

Semantics:

· A key names an implementation label used by at least one
  component or path.
· declared is a list of dependency identifiers that the analyst
  states exist. This list is the same as the existing
  implementation_dependencies entry for the implementation; if
  both are present, they must be equal.
· possible is a list of dependency identifiers that the analyst
  states may exist. This list is the new information in v0.3.0.
· An implementation not present has no declared and no possible
  dependencies.
· A list may be empty.
· Identifiers are case-sensitive.
· Duplicates within a list are rejected.

2.2 Relationship to implementation_dependencies

implementation_dependencies (from beta) remains valid. In v0.3.0:

· If implementation_dependencies is present for an implementation
  and dependency_uncertainty is absent, declared is taken from
  implementation_dependencies.
· If dependency_uncertainty is present, its declared field must
  match implementation_dependencies where both are present.
· A configuration may use either field, or both, provided they are
  consistent.

2.3 What "possible" is not

A possible dependency is not:

· a dependency with a probability;
· a dependency with a weight;
· a dependency that is assumed to exist for any single computation;
· a dependency that is automatically included in Impact_min.

It is a dependency that enters only the computation of
Impact_max, and only when the analyst has declared which
implementations it may affect.

---


## 3. Semantics

### 3.1 Declared dependencies

`Declared(i)` is the set of dependency identifiers declared for
implementation `i`. It is taken from `dependency_uncertainty[i].declared`
if present, otherwise from `implementation_dependencies[i]`.

### 3.2 Possible dependencies

`Possible(i)` is the set of dependency identifiers that *may* exist
for implementation `i`. It is taken from
`dependency_uncertainty[i].possible`.

A possible dependency declared for one implementation does not
automatically apply to another. The analyst declares it per
implementation.

### 3.3 The two failure scenarios

For a failure scenario `d` with failed dependencies `F_D(d)`:

**Lower bound.** `Impact_min` is computed as in beta, using only
declared dependencies:

```

Affected_min(i, d) :=
[ i in F_I(d) ]
OR
[ Declared(i) ∩ F_D(d) is non-empty ]

Impact_min(d) := |{ c : NOT Capable_min(c, d) }| / N

```

**Upper bound.** `Impact_max` is computed as if every possible
dependency exists:

```

Affected_max(i, d) :=
[ i in F_I(d) ]
OR
[ (Declared(i) ∪ Possible(i)) ∩ F_D(d) is non-empty ]

Impact_max(d) := |{ c : NOT Capable_max(c, d) }| / N

```

The two bounds use the same `Capable` structure as beta, with
`Affected_min` or `Affected_max` in place of `Affected`.

### 3.4 Properties

The following properties are part of the specification and must be
tested:

1. **Ordering.**
```

0 <= Impact_min(d) <= Impact_max(d) <= 1

```
2. **Declared-only equivalence.** For a configuration where every
   `possible` list is empty:
```

Impact_min(d) = Impact_max(d) = Impact_B+(d)

```
   where `Impact_B+(d)` is the beta metric.
3. **Monotonicity in possible.** Adding a dependency to `Possible(i)`
   can only increase `Impact_max` or leave it unchanged. It never
   decreases it.
4. **Monotonicity in declared.** Adding a dependency to `Declared(i)`
   can only increase `Impact_min` or leave it unchanged.
5. **Bounds are not probabilities.** `Impact_min` and `Impact_max`
   are deterministic values under two specific assumptions. They are
   not "confidence intervals".

### 3.5 Scope of the bounds

The bounds are computed under the analyst's declared knowledge:

- `Impact_min` assumes **no** possible dependency exists.
- `Impact_max` assumes **every** possible dependency exists.

The bounds quantify the spread between these two assumptions. They
do **not** quantify ignorance about dependencies the analyst has not
considered. A `possible` list that is incomplete produces bounds
that may not contain the actual impact.

This is a documented limit, not a defect. The model represents
declared uncertainty, not the absence of knowledge.

---

## 4. Relationship to v0.2.0-beta

### 4.1 `Impact_B+` is retained

The beta metric `Impact_B+(d)` remains available. For a configuration
without `dependency_uncertainty`, or with empty `possible` lists,
v0.3.0 produces the same `Impact_B+(d)` as beta.

### 4.2 Regression invariant

For every configuration `C` and every scenario `d`:

```

If every Possible(i) is empty in C:
Impact_min(d) = Impact_max(d) = Impact_B+(d)

```

This is the regression invariant of v0.3.0. It is checked by tests
over all beta configurations.

### 4.3 New metric names

v0.3.0 adds two metric names:

- `Impact_min(d)`: lower bound, declared-only.
- `Impact_max(d)`: upper bound, declared-plus-possible.

`Impact_B+(d)` is preserved as the beta value. It equals `Impact_min(d)`
when possible lists are empty.

---

## 5. Validation rules

The following rules extend the v0.2.0-beta validation layer. All
existing error codes remain in force.

### 5.1 New error codes (configuration)

| Code | Trigger |
|------|---------|
| `DEPENDENCY_UNCERTAINTY_INVALID_TYPE` | `dependency_uncertainty` is present but not an object. |
| `DEPENDENCY_UNCERTAINTY_UNKNOWN_IMPLEMENTATION` | A key is not used by any component or path. |
| `DEPENDENCY_UNCERTAINTY_INVALID_SECTION` | A value is not an object with `declared` and/or `possible`. |
| `DEPENDENCY_UNCERTAINTY_INVALID_LIST` | `declared` or `possible` is not a list. |
| `DEPENDENCY_UNCERTAINTY_INVALID_NAME` | An identifier is empty, whitespace-only, or non-string. |
| `DEPENDENCY_UNCERTAINTY_DUPLICATE` | An identifier appears twice in the same list. |
| `DEPENDENCY_UNCERTAINTY_DECLARED_MISMATCH` | `declared` differs from `implementation_dependencies` where both are present. |

### 5.2 Consistency with beta

If `implementation_dependencies` and `dependency_uncertainty` are
both present for an implementation, and the `declared` lists differ,
the configuration is invalid (`DEPENDENCY_UNCERTAINTY_DECLARED_MISMATCH`).

### 5.3 Backward compatibility

A configuration without `dependency_uncertainty` is valid. All beta
configurations remain valid.

---

## 6. Test plan

### 6.1 Regression

- All 255 beta tests pass.
- For every beta configuration and every scenario:
  `Impact_min(d) = Impact_max(d) = Impact_B+(d)` (since possible
  lists are empty).

### 6.2 Bound semantics

| Case | Expected |
|------|----------|
| Empty possible lists | `Impact_min = Impact_max` |
| One possible dependency, fails | `Impact_min` unchanged, `Impact_max` may rise |
| Two implementations share a possible dependency | Both may be affected in `Impact_max` |
| Possible dependency not in `F_D(d)` | Neither bound changes |
| Declared and possible both fail | `Impact_min = Impact_max` |

### 6.3 Invariants

For every valid configuration and every scenario `d`:

- `0 <= Impact_min(d) <= Impact_max(d) <= 1`.
- If every `Possible(i)` is empty:
  `Impact_min(d) = Impact_max(d) = Impact_B+(d)`.
- Adding a dependency to `Possible(i)` does not decrease
  `Impact_max(d)`.
- Adding a dependency to `Declared(i)` does not decrease
  `Impact_min(d)`.

### 6.4 The critical test (full uncertainty gap)

A configuration and scenario designed so that:

- `Impact_min(d) = 0.0`.
- `Impact_max(d) = 1.0`.

This case demonstrates that the model can represent a **complete**
uncertainty gap, rather than hiding it behind a single value.

**Design sketch.** One component with one requirement and two
implementation paths. Path 1 uses `Lib-A`; Path 2 uses `Lib-B`. The
scenario names a failed dependency `shared-dep`.

- `Declared(Lib-A) = []`, `Declared(Lib-B) = []`.
- `Possible(Lib-A) = ["shared-dep"]`, `Possible(Lib-B) = []`.

Under `Impact_min`, `shared-dep` is not declared anywhere, so no
implementation is affected, so `Impact_min = 0.0`. Under
`Impact_max`, `shared-dep` is possible for `Lib-A`, so `Lib-A` is
affected; `Lib-B` is not, but only one path is needed and `Lib-B`
remains available. So `Impact_max = 0.0` as well.

This is **not** the 0-to-1 case. To reach 0-to-1, both paths must
depend on `shared-dep` under the upper bound, but neither under the
lower bound:

- `Declared(Lib-A) = []`, `Declared(Lib-B) = []`.
- `Possible(Lib-A) = ["shared-dep"]`, `Possible(Lib-B) = ["shared-dep"]`.

Under `Impact_min`, `shared-dep` is not declared, so no path is
affected, so the component is capable, so `Impact_min = 0.0`. Under
`Impact_max`, `shared-dep` is possible for both paths, so both are
affected, so the component is incapable, so `Impact_max = 1.0`.

The gap is the full unit interval. This is the central test of
v0.3.0.

### 6.5 Edge cases

| Case | Expected |
|------|----------|
| `dependency_uncertainty` absent | Treated as empty for all implementations |
| Implementation with empty `possible` | `Possible(i) = empty set` |
| Scenario names a dependency in `Possible(i)` but not in `Declared(i)` | `Impact_min` unchanged; `Impact_max` may rise |
| Scenario names no dependencies | `Impact_min = Impact_max = 0` |
| Same possible dependency for two implementations | Both affected in `Impact_max` if the dependency fails |

---

## 7. Beta roadmap

| Step | Work |
|------|------|
| V3-01 | `dependency_uncertainty` schema and validation |
| V3-02 | `Impact_min` and `Impact_max` metrics |
| V3-03 | Report integration and CLI |
| V3-04 | Regression and compatibility (255 beta tests) |
| V3-05 | New experiments (the 0-to-1 case; additional scenarios) |

V3-01 through V3-04 are prerequisites for V3-05.

---

## 8. What v0.3.0 does not claim

> Dependency uncertainty bounds quantify the impact of user-declared
> possible dependencies. They do not establish actual dependency
> discovery or guarantee security independence.

Additional non-claims:

- That the declared `possible` list is exhaustive.
- That `Impact_max` equals the impact of all hidden dependencies.
- That `Impact_min` equals the impact of all actual dependencies.
- That the interval `[Impact_min, Impact_max]` contains the actual
  impact for any real deployment.
- That bounds are probabilities.
- That bounds can be combined into a composite security score.

---

## 9. Summary of decisions

| Question | Decision |
|----------|----------|
| Where declared dependencies live | `implementation_dependencies` (from beta) or `dependency_uncertainty[i].declared` |
| Where possible dependencies live | `dependency_uncertainty[i].possible` |
| Computation | `Impact_min` uses declared only; `Impact_max` uses declared + possible |
| Probabilities | Not used |
| Weights | Not used |
| Discovery | Not performed |
| Unknown dependencies | Out of scope (not bounded) |
| Bounds | Deterministic, not probabilistic |
| Regression | Empty possible lists -> `Impact_min = Impact_max = Impact_B+` |
| Critical test | 0-to-1 uncertainty gap |
| Composite score | Not added |

---

*Specification draft. No code changes are made until this
specification is reviewed and approved.*
