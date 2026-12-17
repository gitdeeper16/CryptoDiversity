# Dependency-Aware Resilience: From Declared Dependencies to Computable Failure Boundaries

**Version:** v0.2.0-beta
**Status:** Draft (pre-review)
**Date:** December 2026
**Author:** Samir Baladi
**Affiliation:** Ronin Institute / Rite of Renaissance
**ORCID:** 0009-0003-8903-0029
**License:** MIT (code) + CC BY 4.0 (documentation and paper)

---

## Abstract

Version 0.2.0-alpha of CryptoDiversity introduced implementation paths
and made Implementation Exposure and Implementation Failure Impact
distinct quantities. It also documented a boundary: the model treated
distinct implementation labels as independent, and could therefore
report *Apparent Implementation Resilience* that would disappear if
two labels shared a transitive dependency.

This paper removes that boundary from the analytical realm and brings
it into the engine. We introduce two additions:

- `implementation_dependencies`: a declared mapping from implementation
  labels to their transitive dependencies, part of the configuration.
- `failure_scenario`: a description of which implementations and which
  dependencies fail, part of the analysis request.

The model computes a new metric `Impact_B+(d)` for a scenario `d`, and
retains `Impact_B(i)` unchanged for regression. A scenario that names
only an implementation `i` reproduces `Impact_B(i)` exactly.

We report one experiment, **BETA-05**, that reproduces the analytical
result of D-006 inside the engine. The gap between the two readings of
resilience (Apparent vs Dependency-Aware) is 1.0 in the tested case:
the model reports `Impact = 0.0` under the alpha reading and
`Impact = 1.0` under the beta reading of the same configuration.

The model does not discover dependencies, prove independence, or
predict failures. It represents declared structural dependencies and
computes their consequences under declared failure scenarios. Partial
implementation failure and dynamic dependency changes remain out of
scope.

**Keywords:** post-quantum cryptography; cryptographic diversity;
dependency-aware resilience; implementation dependencies; failure
scenarios.

---

## 1. Introduction

### 1.1 From alpha to beta

Version 0.2.0-alpha introduced implementation paths and a path-aware
capability relation. It showed (D-004, D-005) that Exposure and
Impact_B are distinct when alternative paths exist.

It also showed a limit (D-006). The model treats implementation labels
as independent. When two labels share a declared transitive
dependency, the model reports Apparent Implementation Resilience that
disappears under an analysis that accounts for the shared dependency.
In the tested case, Impact rose from 0.0 to 1.0.

Beta addresses the limit. The question it answers is:

> Can dependency-aware analysis distinguish genuine implementation
> resilience from apparent resilience when alternative
> implementations share common failure dependencies?

The answer is yes, and the present paper makes the distinction
computable inside the engine.

### 1.2 What changes and what does not

**Change 1.** A configuration may declare `implementation_dependencies`:
a mapping from implementation labels to their dependencies. The list
contains the **full transitive set** the model uses; no dependency
graph is built.

**Change 2.** An analysis request may include a `failure_scenario`:
two optional lists of names, one for implementations and one for
dependencies.

**Change 3.** A new metric `Impact_B+(d)` is computed for a scenario
`d`. It counts components that lose capability when every
implementation affected by `d` is unavailable.

**Nothing else changes.** `Impact_B(i)`, `Exposure(i)`, and
`R(i) = 1 - Impact_B(i)` are retained. Every v0.1.0 and alpha
configuration produces the same values in beta. The regression
invariant — `Impact_B+` with a single implementation and no
dependencies equals `Impact_B(i)` — is verified by 28 tests over 18
configurations.

### 1.3 Contributions

1. **Dependency schema.** A declared mapping from implementations to
   transitive dependencies, with five validation error codes.
2. **Failure scenarios.** A request-level description of failure,
   with four validation error codes and a Python API.
3. **Dependency-aware metrics.** `Affected`, `Available`,
   `Capable_B+`, `Impact_B+`, plus a regression helper.
4. **BETA-05.** Reproduction of D-006 inside the engine. The gap
   between the two resilience readings is measured and reported.

### 1.4 Non-claims

- That dependencies listed in a configuration are exhaustive.
- That the absence of a declared dependency is evidence of
  independence.
- That the model represents security independence.
- That `Impact_B+(d)` measures security.
- That scenarios naming arbitrary combinations correspond to realistic
  failures.
- That transitive dependencies not declared are represented.

The model represents **declared structural dependencies** and computes
their consequences under **declared failure scenarios**.

### 1.5 Organization

Section 2 recalls the alpha model and identifies the boundary. Section
3 defines the beta additions. Section 4 describes BETA-05. Section 5
reports results. Section 6 discusses the two readings of resilience.
Section 7 lists limits and deferred questions. Section 8 concludes.

---

## 2. The Alpha Model and Its Boundary

### 2.1 Recap

In alpha, a configuration is a set of components. Each component has
requirements, and each requirement has implementation paths: pairs of
`(algorithm, implementation)`. A component is capable under failure of
implementation `i` if every requirement has a path outside `i`.

The metrics are:

```

Exposure(i) = |{c : exists path p in c with Implementation(p) = i}| / N
Impact_B(i) = |{c : NOT Capable_B(c, i)}| / N
R(i) = 1 - Impact_B(i)

```

### 2.2 The boundary

The alpha model treats distinct implementation labels as independent
failure domains. D-006 showed that when two labels share a declared
transitive dependency, the model can report Apparent Implementation
Resilience that disappears under Dependency-Aware analysis.

The gap in the tested case was 1.0: Impact moved from 0.0 to 1.0 when
the shared dependency was modeled.

### 2.3 What beta changes

Beta does not change the alpha model's definitions. It adds:

- a representation of declared dependencies between implementations;
- a representation of failure scenarios that name implementations,
  dependencies, or both;
- a metric that computes impact under a scenario.

`Impact_B(i)` is retained. The regression invariant ensures that a
scenario naming only `i` reproduces `Impact_B(i)`.

---

## 3. The Beta Additions

### 3.1 `implementation_dependencies`

At the top level of a configuration:

```json
{
  "implementation_dependencies": {
    "Lib-A": ["common-crypto-core"],
    "Lib-B": ["common-crypto-core"],
    "Lib-C": ["independent-runtime"]
  }
}
```

Semantics:

· A key names an implementation label used by at least one component
  or path.
· A value is a list of dependency identifiers.
· The list is the full set the model uses. Transitive expansion is
  not performed; if a dependency depends on another, both must be
  listed explicitly.
· An implementation not present has no declared dependencies.
· Dependencies are case-sensitive.
· The same dependency may appear under multiple implementations. This
  is the representation of a shared dependency.
· Duplicates within one implementation's list are rejected.

3.2 failure_scenario

At analysis time:

```json
{
  "failure_scenario": {
    "failed_dependencies": ["common-crypto-core"],
    "failed_implementations": ["Lib-B"]
  }
}
```

Both lists are optional. Duplicate names have no additional effect. A
scenario with both lists empty represents "no failure" and yields
Impact_B+(d) = 0.

3.3 Affected implementations

For a scenario d, let F_I(d) be the set of implementation names and
F_D(d) the set of dependency names:

```
Affected(i, d) :=
    [ i in F_I(d) ]
    OR
    [ Dependencies(i) ∩ F_D(d) is non-empty ]
```

The two causes are unified. A name and a dependency that both affect
i produce Affected(i, d) = true once.

3.4 Available paths and capability

```
Available(p, d) := NOT Affected(Implementation(p), d)

Capable_B+(c, d) :=
    AND over r in Requirements(c) of
        [ EXISTS p in Paths(r) : Available(p, d) ]
```

The AND over requirements is the same as in alpha. Only the
availability predicate has changed.

3.5 Impact and regression

```
Impact_B+(d) := |{c : NOT Capable_B+(c, d)}| / N
```

The regression invariant:

```
Impact_B+( { failed_implementations: [i],
              failed_dependencies: [] } )
=
Impact_B(i)
```

is verified by 28 tests over the 18 configurations of the repository,
plus the beta configuration.

3.6 Exposure in beta

Exposure remains a property of an implementation. There is no
Exposure_B+(d). A scenario can name multiple implementations and
dependencies, and a single scenario Exposure would conflate them. The
report lists Exposure(i) for each implementation relevant to the
scenario; the list is informational.

---

## 4. BETA-05: Reproducing D-006 Inside the Engine

4.1 Design

Three configurations with one component and one requirement (kem):

Config Paths Declared dependencies
D006_A Lib-A, Lib-B none
D006_B Lib-A, Lib-B Lib-A and Lib-B both depend on common-crypto-core
D006_C Lib-A, Lib-B, Lib-C Lib-A and Lib-B depend on common-crypto-core; Lib-C independent

Scenario: failed_dependencies = ["common-crypto-core"].

4.2 Prediction

· D006_A: no shared dependency; the scenario's dependency is not
  declared, so the scenario is empty and Impact_B+ = 0.0.
· D006_B: common-crypto-core fails; both Lib-A and Lib-B are
  affected; the component loses capability; Impact_B+ = 1.0.
· D006_C: common-crypto-core fails; Lib-C remains available; the
  component keeps capability; Impact_B+ = 0.0.

4.3 Correspondence with the analytical D-006

The original D-006 (in reports/d006_frozen.md) computed
Impact_shared analytically, outside the engine. BETA-05 uses the
same configurations and the same scenario, but computes Impact_B+
inside the engine. The two must agree.

---


## 5. Results

### 5.1 Summary

| Config | Alpha Impact(Lib-A) | Beta Impact(dep failure) | D-006 (analytical) |
|--------|:-------------------:|:------------------------:|:------------------:|
| D006_A | 0.0 | 0.0 | 0.0 |
| D006_B | 0.0 | **1.0** | **1.0** |
| D006_C | 0.0 | 0.0 | 0.0 |

Values verified against `reports/beta05_summary.json`.

The three readings agree. The gap that D-006 measured analytically is
reproduced by the engine.

### 5.2 Interpretation

**D006_A** is the baseline: no shared dependency, no failure to apply,
`Impact_B+ = 0.0`. Alpha and beta agree trivially.

**D006_B** is the central case. In alpha, the model treats Lib-B as an
independent fallback and reports `Impact_B = 0.0`. In beta, the
scenario names `common-crypto-core`, which both Lib-A and Lib-B
declare; both become affected; the component loses capability;
`Impact_B+ = 1.0`. The Apparent Implementation Resilience reported by
alpha is not preserved under the beta scenario.

**D006_C** is the counterpoint. A third path (Lib-C) is declared
independent of `common-crypto-core`. When the shared dependency fails,
Lib-C remains. The component keeps capability; `Impact_B+ = 0.0`. This
confirms that the beta model distinguishes "more paths" from "at least
one independent path".

---

## 6. Discussion

### 6.1 Two readings of resilience

Alpha and beta read the same configuration differently:

- **Alpha reading.** Implementation labels are independent failure
  domains. Resilience counts paths that do not share a label.
- **Beta reading.** Implementations declare dependencies. Resilience
  counts paths whose declared dependency sets do not intersect the
  failure set.

The two readings coincide when no dependencies are declared. They
diverge when a shared dependency exists. The divergence is not an
error in either reading: each is internally consistent, and the
question of which reading applies is a question about what the analyst
knows about the deployment.

### 6.2 Apparent vs Dependency-Aware Resilience

We retain the two terms introduced in D-006.

- **Apparent Implementation Resilience** is what alpha reports. It is
  a structural statement about independence of implementation labels.
- **Dependency-Aware Resilience** is what beta reports under a
  scenario. It is a structural statement about independence of failure
  domains, given the declared dependencies.

The two are not in conflict. They answer different questions. The
contribution of beta is to make both computable from the same
configuration, with the choice of question made explicit at the
analysis call.

### 6.3 The regression invariant

The invariant `Impact_B+({failed_implementations: [i]}) = Impact_B(i)`
is the formal statement that beta preserves alpha when no dependency
is declared. It is verified by 28 tests over 19 configurations
(18 from the repository plus the beta fixture). The invariant is not
an implementation detail; it is the connection between the two
readings that makes both available in one engine.

### 6.4 What beta does not claim

- That the declared dependency list is exhaustive.
- That the absence of a declared dependency is evidence of
  independence.
- That the model represents security independence.
- That scenarios naming arbitrary combinations correspond to realistic
  failures.
- That dynamic dependency changes are represented.

The model represents **declared structural dependencies** and computes
their consequences under **declared failure scenarios**.

---

## 7. Limitations and Future Work

### 7.1 Limitations

- **Declared dependencies only.** No automatic discovery. No
  transitive closure.
- **Static dependencies.** Dependencies do not change during analysis.
- **Total implementation failure.** Partial failure is not modeled.
- **Single failure scenario per analysis.** Multiple scenarios are
  computed independently.
- **Broad-family taxonomy.** Subtypes are not separated.

### 7.2 Future work

Two directions are natural extensions, to be considered for a later
version:

1. **Partial failure.** An implementation that loses some functions
   but retains others. This requires a notion of partial capability
   that the current model does not have.
2. **Dynamic dependencies.** Dependencies that change over time.
   This would require a temporal model that the current static
   analysis does not provide.

Neither is a commitment. Both are questions that the present paper
makes more precise.

---

## 8. Conclusion

Version 0.2.0-beta brings into the engine a distinction that D-006
had measured analytically. The configuration can declare dependencies
between implementations; the analysis can name a failure scenario;
the model computes `Impact_B+(d)` under that scenario and preserves
`Impact_B(i)` for regression.

BETA-05 reproduces the analytical D-006 inside the engine: the three
readings agree on the three tested configurations, and the gap
between Apparent and Dependency-Aware Resilience is 1.0 in the
central case.

The paper's central claim is modest. **Dependency-aware analysis makes
computable a distinction that implementation counting cannot
express.** It does not claim that the resulting numbers measure
security. It claims that they describe structure, and that structure
matters when the question is which paths survive a failure.

The model's boundaries are documented on two fronts — partial
implementation failure and dynamic dependencies — and both remain out
of scope for beta. Whether either should be addressed in a later
version is a question the evidence in this paper makes it possible to
ask.

---

## Appendix A — Configurations

All configurations are in `tests/fixtures/configs/v0.2.0-beta/`.

- `deps_valid.json`
- `d006_a_independent.json`
- `d006_b_shared.json`
- `d006_c_third_independent.json`

## Appendix B — Numerical Results

- `reports/beta05_summary.json`

## Appendix C — Test Suite

- 255 tests total.
- 91% statement coverage.
- All v0.1.0 and v0.2.0-alpha tests pass unchanged.
- 28 regression tests confirm `Impact_B+` with a single
  implementation equals `Impact_B`.

---

*Draft v0.2.0-beta. Pre-review. Comments welcome.*
