# Path-Aware Implementation Resilience: From Implementation Counting to Dependency-Aware Analysis

**Version:** v0.2.0-alpha
**Status:** Draft (pre-review)
**Date:** December 2026
**Author:** Samir Baladi
**Affiliation:** Ronin Institute / Rite of Renaissance
**ORCID:** 0009-0003-8903-0029
**License:** MIT (code) + CC BY 4.0 (documentation and paper)

---

## Abstract

Version 0.1.0 of CryptoDiversity separated two axes of cryptographic
dependency: mathematical assumption family (Type A) and software
implementation (Type B). In that version, a modeling assumption made
the two Type B metrics — Implementation Exposure and Implementation
Failure Impact — numerically equal: a component assigned to an
implementation was assumed to lose all capability if that
implementation failed. This paper removes that assumption.

We introduce **implementation paths**: multiple software
implementations of the same required function, declared per
requirement. A component remains capable under failure of
implementation `i` only if every requirement has at least one path
outside `i`. This makes Exposure and Impact_B distinct quantities and
turns the Type B analysis from *implementation counting* into
*path-aware resilience*.

We report three experiments on synthetic configurations. **D-004**
shows that two configurations with identical Exposure (1.0) can have
different Impact_B (1.0 vs 0.0) because of alternative implementation
paths. **D-005** shows that under total failure of a shared
implementation, Impact_B falls below Exposure when some components
have complete alternatives and others do not. **D-006** shows the
boundary of the model: when two "distinct" implementations share a
declared transitive dependency, the model can report Apparent
Implementation Resilience that disappears under Dependency-Aware
analysis (Impact rises from 0.0 to 1.0 in the tested case).

The model does not represent partial implementation failure or
shared transitive dependencies. These are documented boundaries, not
experimental shortcomings. Whether they should become first-class
concerns is a question for a later version, not for this one.

**Keywords:** post-quantum cryptography; cryptographic diversity;
implementation dependency; path-aware resilience; dependency risk.

---

## 1. Introduction

### 1.1 The question

Version 0.1.0 of CryptoDiversity introduced a framework for measuring
two independent axes of cryptographic dependency:

- **Type A**: mathematical assumption family (LAT, COD, HASH).
- **Type B**: software implementation (builds, libraries, artifacts).

In v0.1.0, Type B was deliberately limited. Each component declared a
single implementation. A failure of that implementation was assumed
to remove the component's capability entirely. Consequently, the two
Type B metrics — Implementation Exposure and Implementation Failure
Impact — were numerically equal by construction:

```

Exposure(i) = Impact_B(i)     (v0.1.0, by modeling assumption)

```

This equality was documented as a limit, not a conceptual identity.
The paper reported it as such and deferred the modeling of
alternative implementation paths to a later version.

The present paper removes that limit. The central question is:

> Can two configurations with identical Implementation Exposure have
> different Implementation Failure Impact, because their alternative
> implementation paths differ?

The answer is yes, and the framework we introduce makes the
difference computable from the configuration rather than assumed.

### 1.2 Why the v0.1.0 equality matters

The v0.1.0 equality was not a defect. It was a defensible modeling
choice for a first version: with a single implementation per
component, there is no distinction between depending on an
implementation and losing capability when it fails.

But the equality had a consequence for interpretation. A reader
could conclude that Implementation Exposure and Implementation
Failure Impact measure the same thing. They do not, and the
difference becomes visible as soon as more than one implementation
path exists.

Consider two configurations of one component:

- Configuration A: one implementation path through Library-A.
- Configuration B: two implementation paths, one through Library-A
  and one through Library-B.

Both have Exposure(Library-A) = 1.0. In configuration A, failure of
Library-A removes all capability: Impact_B = 1.0. In configuration B,
the component continues through Library-B: Impact_B = 0.0.

This is the difference the present paper makes measurable.

### 1.3 Contributions

The paper makes four contributions, each limited to the scope of the
experiments reported.

1. **Implementation paths.** A data model in which each requirement
   declares zero or more implementation paths, each a pair of an
   algorithm and an implementation label. The model is backward
   compatible: a configuration without explicit paths is normalized
   to a single path per requirement, using the component-level
   implementation label.

2. **Path-aware capability.** A definition of component capability
   under implementation failure that is a conjunction over all
   requirements of a component. A fallback for one requirement is
   not sufficient; every requirement must have at least one path
   outside the failed implementation.

3. **Two new quantities.** Implementation Resilience `R(i) = 1 −
   Impact_B(i)` as a monotone re-expression of Impact_B, and the
   distinction between *Apparent Implementation Resilience* (what the
   model reports) and *Dependency-Aware Resilience* (what an analysis
   that accounts for shared dependencies would report).

4. **Three experiments.** D-004 (Exposure ≠ Impact_B under
   alternative paths), D-005 (total failure of a shared
   implementation across components with and without alternatives),
   and D-006 (boundary of the model under declared shared transitive
   dependencies).

### 1.4 Non-claims

The paper is explicit about what it does not claim.

- It does not claim that any configuration is more secure than any
  other. The metrics describe the structure of dependency and the
  consequence of a hypothetical failure.
- It does not claim that two implementation labels designate
  independent implementations. The model treats them as independent
  failure domains; this is a modeling assumption, not a security
  claim.
- It does not model partial implementation failure: an implementation
  is assumed to fail as a whole.
- It does not model shared transitive dependencies. D-006 measures
  the gap that this omission creates, but does not close it.
- It does not establish that the tested configurations generalize.
  The claims are about the model, not about real deployments.

### 1.5 Organization

Section 2 recalls the v0.1.0 framework and identifies the assumption
that this paper removes. Section 3 defines implementation paths and
the path-aware capability relation. Section 4 describes the three
experiments. Section 5 reports their results. Section 6 discusses
the distinction between Apparent and Dependency-Aware Resilience.
Section 7 lists the limits and the questions deferred to a later
version. Section 8 concludes. Appendices record the configurations
and the numerical results.

---

## 2. From v0.1.0 to v0.2.0

### 2.1 The v0.1.0 model in brief

In v0.1.0, a *configuration* is a finite set of *N* components. Each
component `c` declares:

- a `primary_family` (LAT, COD, HASH);
- one or more `requirements`, each a functional binding in
  `{kem, sig}`;
- for each requirement, a list of `primary` algorithms and a list of
  `substitutes`;
- a single `implementation` label.

Type A metrics are computed over primary families, as defined in the
v0.1.0 paper. Type B metrics in v0.1.0 are:

```

Exposure(i) = |{ c : implementation(c) = i }| / N
Impact_B(i) = |{ c : implementation(c) = i }| / N

```

The equality is a consequence of the modeling assumption that a
component assigned to implementation `i` loses all capability if `i`
fails. The v0.1.0 paper documents this as a limit (Section 3.3 and
Section 6.3 of that paper) and defers the modeling of alternative
implementation paths to a later version.

### 2.2 What v0.2.0 changes

v0.2.0 changes two things and keeps everything else.

**Change 1.** Each requirement may declare `implementation_paths`:
a list of pairs `(algorithm, implementation)`. If absent, the model
inherits the component-level `implementation` as a single path per
requirement, using the algorithms already declared in `primary` and
`substitutes`.

**Change 2.** The capability relation is redefined. A component is
capable under failure of implementation `i` if and only if **every**
requirement has at least one path whose implementation is not `i`.
The consequence is that Exposure and Impact_B can differ.

**Everything else is preserved.** The Type A metrics are unchanged.
The validation layer is extended by six error codes specific to
implementation paths. The v0.1.0 test suite passes unchanged. Any
v0.1.0 configuration, interpreted by v0.2.0, produces the same
metrics as before.

---

## 3. Implementation Paths and Path-Aware Capability

### 3.1 Data model

`implementation_paths` is declared at the **requirement level**, not
at the component level. A component that requires both `kem` and
`sig` may have different implementation paths for the two
requirements.

```json
{
  "function": "kem",
  "primary": ["ML-KEM"],
  "substitutes": ["HQC"],
  "implementation_paths": [
    {"algorithm": "ML-KEM", "implementation": "Library-A"},
    {"algorithm": "ML-KEM", "implementation": "Library-B"},
    {"algorithm": "HQC", "implementation": "Library-C"}
  ]
}
```

Each path is valid for a requirement if and only if its algorithm
appears in primary ∪ substitutes for that requirement and its
function matches the requirement's function. Six error codes in the
validation layer check these conditions.

3.2 Normalization

When implementation_paths is absent for a requirement r of a
component c with implementation label I, the loader inserts a set
of paths, one for each algorithm in primary(r) ∪ substitutes(r),
all with implementation I:

```
Paths(r) = { (a, I) : a ∈ primary(r) ∪ substitutes(r) }
```

This is the v0.1.0 degeneracy: one implementation per requirement,
every requirement depending on it. The user is not required to
modify configuration files.

3.3 Capability under implementation failure

Let Paths(r) be the set of valid paths for requirement r. A
component c is capable under failure of implementation i if and
only if every requirement of c has at least one path whose
implementation is not i:

```
Capable_B(c, i) :=
  ∧_{r ∈ Requirements(c)}
    [ ∃ p ∈ Paths(r) : Implementation(p) ≠ i ]
```

The conjunction is the key point. A fallback for one requirement is
not enough. A component that requires kem and sig remains capable
only if both requirements have a path outside i.

3.4 Metrics

Exposure is a counting metric. It does not change shape from v0.1.0,
but its meaning is clarified: it counts components that depend on
an implementation, through at least one path.

```
Exposure(i) =
  |{ c ∈ Components :
       ∃ r ∈ Requirements(c),
       ∃ p ∈ Paths(r) :
         Implementation(p) = i }|
  / N
```

Impact_B counts components that lose capability if implementation
i fails:

```
Impact_B(i) =
  |{ c ∈ Components : ¬Capable_B(c, i) }|
  / N
```

Implementation Resilience is the complement:

```
R(i) = 1 − Impact_B(i)
```

3.5 Invariants

The following invariants hold for every valid configuration and every
implementation i:

· 0 ≤ Impact_B(i) ≤ 1, 0 ≤ Exposure(i) ≤ 1, 0 ≤ R(i) ≤ 1.
· R(i) = 1 − Impact_B(i).
· Impact_B(i) ≤ Exposure(i). A component cannot lose capability
  because of an implementation it does not depend on.
· For any configuration without explicit implementation_paths:
  Exposure(i) = Impact_B(i) for every i. This is the v0.1.0
  degeneracy.
· Adding implementation paths never decreases R(i).

The inequality Impact_B(i) ≤ Exposure(i) is checked at runtime by
the test suite and by an assertion in the metric implementation.

---

## 4. Experimental Design

### 4.1 Purpose and status

The three experiments reported here test specific aspects of the
path-aware model. All three are CLOSED. All configurations are
synthetic and are defined in tests/fixtures/configs/v0.2.0/. All
values are frozen in reports/dXXX_summary.json.

The experiments are designed to answer three separate questions:

· D-004: Can Exposure and Impact_B differ when alternative paths
  exist?
· D-005: Under total failure of a shared implementation, does
  Impact_B fall below Exposure for components with complete
  alternatives?
· D-006: What gap does the model leave when two implementations
  share a declared transitive dependency?

The three questions are independent. D-004 tests the existence of
the new distinction; D-005 tests it at the level of a multi-component
configuration; D-006 tests its boundary.

### 4.2 D-004: Alternative Implementation Paths

Configurations.

· D004_A: one implementation path (Library-A).
· D004_B: two implementation paths (Library-A, Library-B).
· D004_C: two paths for kem (Library-A, Library-B), one for sig
  (Library-A only).

Prediction. D004_A and D004_B should have the same Exposure
(1.0) and different Impact_B (1.0 and 0.0). D004_C should have
Impact_B = 1.0 despite the kem alternative, because the sig
requirement has no alternative.

### 4.3 D-005: Total Implementation Failure

Configurations.

· D005_A: two components, both depending on Library-A, no
  alternatives. Reference case.
· D005_B: three components on Library-A. A and C have complete
  alternatives; B does not.
· D005_C: one component with two requirements. kem has an
  alternative, sig does not.

Prediction. D005_A should have Impact_B = Exposure. D005_B should
have Impact_B < Exposure, because A and C survive. D005_C should have
Impact_B = 1.0, because the sig requirement has no alternative.

### 4.4 D-006: Shared Dependency Failure

Configurations. All three have one component with two
implementation paths, one through Library-A and one through Library-B.
The configurations differ only in the declared shared dependencies:

· D006_A: no shared dependency. Baseline.
· D006_B: Library-A and Library-B share a declared dependency,
  common-crypto-core.
· D006_C: same as D006_B, plus a third path through Library-C, which
  is independent.

Prediction. Under Dependency-Aware analysis, failure of
common-crypto-core removes both Library-A and Library-B. D006_B
should have Impact_shared = 1.0, while the model reports
Impact_alpha = 0.0. D006_C should have Impact_shared = 0.0, because
Library-C remains.

Note. The shared dependency is part of the analysis scenario, not
of the configuration schema. The model does not represent it.

---


## 5. Results

### 5.1 Summary of findings

**Finding 1 (D-004).** Two configurations with identical Exposure
can have different Impact_B. Exposure is a structural count; Impact_B
is a functional consequence.

**Finding 2 (D-004).** A component that requires two functions
remains capable under failure of an implementation only if both
functions have a path outside it. The conjunction is real, not a
formality: D004_C has an alternative for `kem` and none for `sig`,
and the component loses capability.

**Finding 3 (D-005).** Under total failure of a shared
implementation, Impact_B falls below Exposure when some components
have complete alternatives. The model reports Apparent
Implementation Resilience that is real for those components.

**Finding 4 (D-006).** The model does not represent shared transitive
dependencies. When two distinct implementation labels share a
declared dependency, the model can report Apparent Implementation
Resilience that disappears under Dependency-Aware analysis. In the
tested case, Impact rises from 0.0 to 1.0.

### 5.2 D-004 results

| Config | Exposure(Lib-A) | Impact_B(Lib-A) | Incapable |
|--------|:---------------:|:---------------:|-----------|
| D004_A | 1.0 | 1.0 | A |
| D004_B | 1.0 | 0.0 | — |
| D004_C | 1.0 | 1.0 | A |

D004_A and D004_B have identical Exposure and different Impact. The
difference is structural, not numerical: D004_B has an alternative
path for the only requirement, and the component remains capable.

D004_C demonstrates the conjunction. The component has an alternative
for `kem` (Library-B) but not for `sig` (Library-A only). Failure of
Library-A leaves `kem` satisfied and `sig` unsatisfied; the component
loses capability.

### 5.3 D-005 results

| Config | N | Exposure(Lib-A) | Impact_B(Lib-A) | Incapable |
|--------|---|:---------------:|:---------------:|-----------|
| D005_A | 2 | 1.0 | 1.0 | A, B |
| D005_B | 3 | 1.0 | 0.333 | B |
| D005_C | 1 | 1.0 | 1.0 | A |

D005_A is the reference: no alternatives, so Exposure equals Impact.

D005_B is the central case. All three components depend on
Library-A, so Exposure = 1.0. But A has an alternative for `kem`
and C has an alternative for `sig`; only B has none. Impact_B = 1/3.

D005_C applies the conjunction at a single-component level with two
requirements. The component has an alternative for `kem` and none
for `sig`. Failure of Library-A leaves `kem` satisfied and `sig`
unsatisfied; the component loses capability.

### 5.4 D-006 results

| Config | Impact_alpha | Impact_shared | Gap |
|--------|:------------:|:-------------:|:---:|
| D006_A | 0.0 | 0.0 | 0.0 |
| D006_B | 0.0 | 1.0 | 1.0 |
| D006_C | 0.0 | 0.0 | 0.0 |

D006_A is the baseline: no shared dependency, no gap.

D006_B is the central case. The model treats Library-A and Library-B
as independent; it reports Impact_alpha = 0.0 because Library-B is
seen as a fallback. Under Dependency-Aware analysis, failure of
`common-crypto-core` removes both libraries; the component loses
capability; Impact_shared = 1.0. The gap is 1.0: Impact moves from
0.0 (Apparent Implementation Resilience) to 1.0 (Dependency-Aware
analysis).

D006_C adds a third path through Library-C, which does not depend on
`common-crypto-core`. Failure of the shared dependency removes
Library-A and Library-B, but Library-C remains; Impact_shared = 0.0.
The gap is closed by a genuinely independent path.

---

## 6. Discussion

### 6.1 What changed from v0.1.0

The v0.1.0 model reported an equality: Exposure(i) = Impact_B(i) for
every implementation `i`. The equality was a consequence of the
single-implementation assumption.

The v0.2.0 model reports an inequality in general:
`Impact_B(i) ≤ Exposure(i)`, with equality only when every component
that depends on `i` loses capability if `i` fails. The inequality is
a consequence of the path-aware capability relation.

The change is not a numerical refinement. It is a change in what
the model *sees*. In v0.1.0, an implementation with a fallback and an
implementation without a fallback were treated identically. In
v0.2.0, they are distinguished by the structure of their paths.

### 6.2 Apparent versus Dependency-Aware Resilience

D-006 shows that the model can report Apparent Implementation
Resilience that disappears when a shared dependency fails. This is
not a defect of the model in the strict sense: the model does not
claim to represent shared dependencies, and it says so.

But the distinction matters in practice. An analyst who reads
"Resilience = 1.0" from the tool and does not ask whether the
implementations share a dependency may conclude that the
configuration is resilient, when under a different failure model it
is not.

We therefore separate the two terms.

- **Apparent Implementation Resilience** is what the model reports.
  It is a statement about independence of implementation labels,
  under the model's assumptions.

- **Dependency-Aware Resilience** is what an analysis that accounts
  for shared dependencies would report. It is not currently a metric
  in the tool. It is computed analytically for the configurations of
  D-006 to measure the gap.

The distinction is the main conceptual result of D-006.

### 6.3 The role of independent paths

D006_C is the counterpoint to D006_B. When a third implementation
path is genuinely independent of the shared dependency, the gap
closes. This is the operational lesson: resilience under shared
dependency failure requires at least one path whose failure domain is
genuinely separate, not merely more paths.

Whether such a path exists in a given deployment is outside the
model. The model can express paths; it cannot certify their
independence.

### 6.4 Boundaries of the v0.2.0-alpha model

Two boundaries are documented, not hidden.

- **Partial implementation failure.** The model assumes that failure
  of an implementation is total. An implementation that loses some
  functions but retains others is not representable. This is a limit
  of the model, not of the experiments.
- **Shared transitive dependencies.** The model treats distinct
  implementation labels as independent. If two libraries share a
  dependency, the model does not represent it. D-006 measures the
  consequence; it does not remove the limit.

A later version may address one or both. The evidence in this paper
is a precondition for deciding whether it should.

### 6.5 What this paper does not claim

- It does not claim that a configuration with high Resilience is more
  secure. Resilience describes a structural property under a
  hypothetical failure model.
- It does not claim that implementation paths correspond to
  independent security guarantees. Two paths through the same
  library's two builds are not independent.
- It does not claim that the absence of a declared shared dependency
  is evidence of independence. The model cannot see what is not
  declared.
- It does not claim that the three experiments generalize.

---

## 7. Limitations and Future Work

### 7.1 Limitations

- The experiments are on synthetic configurations. The results
  describe the model, not real deployments.
- The model treats implementation labels as independent. It cannot
  represent shared transitive dependencies (D-006).
- The model treats implementation failure as total. It cannot
  represent partial failure (D-005).
- The taxonomy is broad-family (LAT, COD, HASH). Subtypes are not
  separated.
- The Type B scope is `whole_library`. Finer scopes (algorithm,
  function) are not modeled.

### 7.2 Future work

Two directions are natural extensions, to be considered for a later
version:

1. **Dependency-aware analysis.** Whether shared dependencies should
   become a first-class concern of the model. The evidence in D-006
   suggests the gap is real; whether it is large enough in practice
   to justify extending the model is an empirical question.
2. **Partial failure.** Whether an implementation that loses some
   functions but not all should be representable. This requires a
   notion of partial capability that the current model does not
   have.

Neither is a commitment. Both are questions that the present paper
makes more precise.

---

## 8. Conclusion

Version 0.2.0 removes the equality that v0.1.0 imposed by modeling
assumption. Exposure and Impact_B are now distinct quantities when
alternative implementation paths exist. The distinction is computable
from the configuration, not assumed.

Three experiments fix the scope. D-004 establishes the distinction.
D-005 shows its consequence at the level of multi-component
configurations. D-006 measures its boundary: when implementations
share a dependency that the model does not represent, the model can
report Apparent Implementation Resilience that a Dependency-Aware
analysis would not.

The paper's central claim is modest. **Path-aware modeling makes
visible a distinction that implementation counting cannot express.**
It does not claim that the resulting numbers measure security. It
claims that they describe structure, and that structure matters when
the question is what a failure would affect.

The boundaries of the model are now documented on two fronts:
partial implementation failure and shared transitive dependencies.
Whether either should be addressed in a later version is a question
the evidence in this paper makes it possible to ask.

---

## Appendix A — Configurations

All configurations are in `tests/fixtures/configs/v0.2.0/`.

D-004:
- `d004_a_single.json`
- `d004_b_alt.json`
- `d004_c_mixed.json`

D-005:
- `d005_a_ref.json`
- `d005_b_shared.json`
- `d005_c_multi_req.json`

D-006:
- `d006_a_independent.json`
- `d006_b_shared.json`
- `d006_c_third_independent.json`

The shared-dependency declarations for D-006 are part of
`scripts/run_d006_shared_deps.py`, not of the configuration files.

## Appendix B — Numerical Results

Full numerical results are in:

- `reports/d004_summary.json`
- `reports/d005_summary.json`
- `reports/d006_summary.json`

Frozen records:

- `reports/d004_frozen.md`
- `reports/d005_frozen.md`
- `reports/d006_frozen.md`

## Appendix C — Test Suite

- 169 tests total.
- 94% statement coverage.
- All v0.1.0 tests pass unchanged.

---

*Draft v0.2.0-alpha. Pre-review. Comments welcome.*
