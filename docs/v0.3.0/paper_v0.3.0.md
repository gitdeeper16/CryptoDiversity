# Bounded Resilience: Quantifying Dependency Uncertainty Without Probabilities

**Version:** v0.3.0
**Status:** Draft (pre-review)
**Date:** December 2026
**Author:** Samir Baladi
**Affiliation:** Ronin Institute / Rite of Renaissance
**ORCID:** 0009-0003-8903-0029
**License:** MIT (code) + CC BY 4.0 (documentation and paper)

---

## Abstract

Version 0.2.0-beta of CryptoDiversity treats declared dependencies as
complete: if a dependency is not listed, the model assumes it does not
exist. This is a useful simplification, but it is not a statement
about the real world. A dependency that is not declared may exist and
may matter.

This paper introduces **dependency uncertainty**. The analyst declares
two lists per implementation: the dependencies that *exist* (declared)
and the dependencies that *may* exist (possible). The model computes
two deterministic bounds:

- `Impact_min`: impact under declared-only knowledge.
- `Impact_max`: impact under declared-plus-possible knowledge.

The two bounds bracket the impact under the analyst's declared
knowledge. They do not bracket the impact in the real world, and they
do not quantify ignorance about dependencies the analyst has not
considered. A third state — unknown dependencies — is explicitly
outside the model.

The central test, V3-05, shows that the model can represent a full
0-to-1 uncertainty gap: when a possible dependency is shared by every
path and is not declared for any, `Impact_min = 0.0` and
`Impact_max = 1.0`. The gap is computable, not merely asserted.

**Keywords:** post-quantum cryptography; cryptographic diversity;
dependency uncertainty; bounded resilience; failure scenarios.

---

## 1. Introduction

### 1.1 The problem with declared-only

Version 0.2.0-beta represents declared dependencies and computes
`Impact_B+(d)` for a failure scenario `d`. If a dependency is
declared, the model uses it. If it is not, the model ignores it.

This is a reasonable first step. It is not a statement about the
real world. A dependency that has not been declared may exist. The
model cannot see it, and therefore cannot report its impact.

The gap between "declared" and "actual" is the subject of this paper.

### 1.2 The research question

> When dependencies are partially declared and partially possible,
> can the model compute bounds on `Impact_B+` that reflect the
> analyst's declared uncertainty, without introducing probabilities
> or weights?

The answer is yes, and the bounds are deterministic.

### 1.3 The three knowledge states

v0.3.0 distinguishes three states:

1. **Declared.** The dependency exists. It enters `Impact_min` and
   `Impact_max`.
2. **Possible.** The dependency may exist. It enters `Impact_max`
   only.
3. **Unknown.** No information. Outside the model. Not bounded.

The third state matters. A `possible` list that is incomplete
produces bounds that may not contain the actual impact. The model
quantifies *declared uncertainty*, not *ignorance*.

### 1.4 Contributions

1. **`dependency_uncertainty` field.** A per-implementation mapping
   with `declared` and `possible` lists.
2. **`Impact_min` and `Impact_max`.** Two deterministic bounds under
   two specific assumptions.
3. **`UncertaintyBounds` in the report.** Available through Python
   API, JSON, CSV, and CLI.
4. **V3-05.** The full 0-to-1 gap reproduced inside the engine.
5. **Backward compatibility.** With no possible dependencies,
   `Impact_min = Impact_max = Impact_B+` (beta metric). Verified by
   90 regression tests over all configurations.

### 1.5 Non-claims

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

### 1.6 Organization

Section 2 recalls the beta model. Section 3 defines the uncertainty
model. Section 4 describes V3-05. Section 5 reports results. Section
6 discusses what the bounds mean and what they do not mean. Section
7 lists limits. Section 8 concludes.

---

## 2. From Beta to v0.3.0

### 2.1 The beta model

In v0.2.0-beta, each implementation declares a set of dependencies
through `implementation_dependencies`. A failure scenario names
failed implementations and failed dependencies. The model computes:

```

Affected(i, d) :=
[ i in failed_implementations ]
OR
[ Declared(i) ∩ failed_dependencies ≠ empty ]

Impact_B+(d) := |{c : NOT Capable_B+(c, d)}| / N

```

The declared list is treated as complete. If a dependency is not
listed, it does not exist for the model.

### 2.2 What v0.3.0 adds

v0.3.0 adds a second list per implementation:

- `declared`: dependencies that exist.
- `possible`: dependencies that may exist.

The `declared` list must match `implementation_dependencies` where
both are present. The `possible` list is new.

### 2.3 What v0.3.0 preserves

`Impact_B+(d)` is retained. For a configuration where every
`possible` list is empty:

```

Impact_min(d) = Impact_max(d) = Impact_B+(d)

```

This is the regression invariant. It is verified by 90 tests over
all configurations in the repository.

---

## 3. The Uncertainty Model

### 3.1 Data model

At the top level of a configuration:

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
    }
  }
}
```

Semantics:

· declared must equal implementation_dependencies[i] where both
  are present.
· possible lists dependencies that may exist for i. A possible
  dependency declared for one implementation does not automatically
  apply to another.
· Duplicates within a list are rejected.
· Identifiers are case-sensitive.

3.2 The two affected sets

For a failure scenario d:

```
Affected_min(i, d) :=
    [ i in failed_implementations ]
    OR
    [ Declared(i) ∩ failed_dependencies ≠ empty ]

Affected_max(i, d) :=
    [ i in failed_implementations ]
    OR
    [ (Declared(i) ∪ Possible(i)) ∩ failed_dependencies ≠ empty ]
```

3.3 The two impacts

```
Impact_min(d) := |{c : NOT Capable_min(c, d)}| / N
Impact_max(d) := |{c : NOT Capable_max(c, d)}| / N
```

The Capable structure is the same as beta: AND over requirements
of an available path outside the affected set. Only the affected set
differs.

3.4 Properties

1. Ordering. 0 ≤ Impact_min(d) ≤ Impact_max(d) ≤ 1.
2. Regression. With every Possible(i) empty:
   Impact_min(d) = Impact_max(d) = Impact_B+(d).
3. Monotonicity in possible. Adding a dependency to
   Possible(i) does not decrease Impact_max(d).
4. Monotonicity in declared. Adding a dependency to
   Declared(i) does not decrease Impact_min(d).

3.5 The bounds are not probabilities

Impact_min and Impact_max are deterministic values under two
specific assumptions. They are not "confidence intervals". They are
not "estimates". They do not carry a probability of containing the
actual impact.

They are the answers to two precise questions:

· What is the impact if no possible dependency exists?
· What is the impact if every possible dependency exists?

If the truth lies between these two answers, the bounds bracket it.
If the analyst's possible list is incomplete, the truth may lie
outside the bounds. This is a documented limit, not a defect.

3.6 The three knowledge states and their boundaries

· Declared dependencies are inside the model and affect both
  bounds.
· Possible dependencies are inside the model and affect only the
  upper bound.
· Unknown dependencies are outside the model and affect neither
  bound.

The boundaries of the model are therefore the boundaries of what the
analyst has chosen to declare. The model does not discover
dependencies, and it does not bound what it does not know.

---

## 4. V3-05: The Full 0-to-1 Gap

4.1 Design

One configuration, one component, one requirement (kem), two
implementation paths (Lib-A, Lib-B). Neither path declares
shared-dep. Both paths list shared-dep as possible.

Scenario: fail shared-dep.

4.2 Prediction

Lower bound. shared-dep is not declared anywhere. Under
Impact_min, no implementation is affected. The component remains
capable. Impact_min = 0.0.

Upper bound. shared-dep is possible for both paths. Under
Impact_max, both paths are affected. No path remains available. The
component loses capability. Impact_max = 1.0.

4.3 What the gap means

The gap is the full unit interval. It says: under the analyst's
declared knowledge, the impact could be 0 or it could be 1, depending
on whether the possible dependency actually exists.

This is not a defect. It is the honest answer to a question that the
analyst has left open. The model does not invent a value between 0
and 1, because it has no basis for doing so.

---


## 5. Results

### 5.1 Summary

V3-05 reproduces the full 0-to-1 gap inside the engine:

| Metric | Value |
|--------|-------|
| `Impact_min` | 0.0 |
| `Impact_max` | 1.0 |
| `incapable_min` | `[]` |
| `incapable_max` | `["A"]` |

Values verified against `reports/v3_full_gap.json`.

### 5.2 Regression results

90 regression tests confirm:

- With no possible dependencies, `Impact_min = Impact_max =
  Impact_B+` for every implementation in every configuration.
- With an empty scenario, `Impact_min = Impact_max = 0`.
- `analyze(config)` and `analyze(config, scenario)` behave as in
  beta.

### 5.3 Consistency across interfaces

The bounds are identical when accessed through:

- Python API (`report.uncertainty_bounds`).
- JSON (`report_to_dict`).
- CSV (`report_to_csv_rows`).
- CLI (`--with-bounds`).

This is verified by a dedicated test.

---

## 6. Discussion

### 6.1 What the bounds say

The bounds say: *given the dependencies the analyst has declared and
the dependencies the analyst considers possible, the impact is at
least `Impact_min` and at most `Impact_max`.*

They do **not** say:

- That the actual impact lies in the interval. It may not, if the
  analyst's possible list is incomplete.
- That the interval is narrow. It may be the full unit interval.
- That the bounds are probabilities. They are deterministic values
  under two assumptions.

### 6.2 Why the third state is outside

The model represents *declared uncertainty*. It does not represent
*ignorance*. An unknown dependency is not bounded, because bounding
it would require knowing it exists.

The distinction matters. A `possible` list that is incomplete
produces bounds that may not contain the actual impact. This is not
a bug. It is the model's scope: it quantifies the uncertainty the
analyst has declared, not the uncertainty that exists independently
of the analyst's knowledge.

### 6.3 The relationship to v0.2.0-beta

v0.2.0-beta answered: *given declared dependencies, what is the
impact of a failure?*

v0.3.0 answers: *given declared and possible dependencies, what is
the range of impacts consistent with the analyst's knowledge?*

The two answers are compatible. Beta is the special case of v0.3.0
where every possible list is empty. This is verified by the
regression invariant.

### 6.4 What the paper does not claim

The paper does not claim:

- That the analyst's `possible` list is exhaustive.
- That `Impact_max` equals the impact of all hidden dependencies.
- That `Impact_min` equals the impact of all actual dependencies.
- That the interval `[Impact_min, Impact_max]` contains the actual
  impact.
- That bounds are probabilities.
- That bounds can be combined into a composite security score.

The bounds are deterministic values under two specific assumptions.
They are useful because they make the assumptions explicit.

---

## 7. Limitations and Future Work

### 7.1 Limitations

- **Declared uncertainty only.** Unknown dependencies are not
  bounded.
- **Static dependencies.** Dependencies do not change during
  analysis.
- **Total implementation failure.** Partial failure is not modeled.
- **Single failure scenario per analysis.** Multiple scenarios are
  computed independently.
- **No probabilities.** The model does not assign likelihoods to
  possible dependencies.
- **No discovery.** The model does not find hidden dependencies.

### 7.2 Future work

The natural extension is **dependency discovery**: a way to reduce
the gap by learning about hidden dependencies. This would require
data the model does not have. It is not a commitment.

A second extension is **probabilistic bounds**: assigning
likelihoods to possible dependencies. This would change the nature
of the model from deterministic to stochastic, and would require a
different validation approach. It is not a commitment.

---

## 8. Conclusion

Version 0.3.0 makes computable a distinction that v0.2.0-beta could
not express: the difference between *declared dependencies* and
*possible dependencies*, and the range of impacts consistent with
the analyst's knowledge.

The central test, V3-05, shows a full 0-to-1 gap. The model does
not hide it behind a single value. It reports two bounds and leaves
the interpretation to the analyst.

The paper's central claim is modest. **Bounded resilience makes
explicit what was previously implicit: the impact of a failure
depends on which dependencies exist, and the model knows only what
the analyst has declared.** It does not claim to find what has not
been declared. It claims to compute what follows from what has.

The model's boundaries are documented. The next step — whether to
discover dependencies, whether to assign probabilities, whether to
model partial failure — is a question the present paper makes
possible to ask, not to answer.

---

## Appendix A — Configurations

All configurations are in `tests/fixtures/configs/v0.3.0/`.

- `uncertainty_valid.json`
- `v3_full_gap.json`

## Appendix B — Numerical Results

- `reports/v3_full_gap.json`

## Appendix C — Test Suite

- 387 tests total.
- 91% statement coverage.
- 90 regression tests confirm `Impact_min = Impact_max =
  Impact_B+` when no possible dependencies are declared.
- All v0.1.0, v0.2.0-alpha, and v0.2.0-beta tests pass unchanged.

---

*Draft v0.3.0. Pre-review. Comments welcome.*
