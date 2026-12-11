# CryptoDiversity v0.2.0-beta — Dependency-Aware Resilience Specification

**Feature:** Shared dependency representation and Dependency-Aware Resilience
**Version:** v0.2.0-beta (specification)
**Status:** Draft specification (revised)
**Date:** 2026-12-11
**Author:** Samir Baladi

---

## 1. Motivation and scope

### 1.1 What alpha showed

CryptoDiversity v0.2.0-alpha introduced implementation paths and
path-aware capability. D-004 and D-005 established that Exposure and
Impact_B are distinct when alternative paths exist.

D-006 measured a boundary. The alpha model treats distinct
implementation labels as independent. When two labels share a
declared transitive dependency, the model reports Apparent
Implementation Resilience that disappears under Dependency-Aware
analysis. In the tested case (D006_B), Impact rose from 0.0 to 1.0.

Beta addresses this boundary. It represents dependencies between
implementations explicitly and computes capability under failure
scenarios that name both implementations and dependencies.

### 1.2 Research question

> Can dependency-aware analysis distinguish genuine implementation
> resilience from apparent resilience when alternative
> implementations share common failure dependencies?

The question is not whether the gap exists (D-006 showed it does),
but whether the model can represent it, compute it, and preserve the
alpha results when no dependencies are shared.

### 1.3 Dependency semantics: direct vs transitive

`implementation_dependencies` declares the **full set of dependencies**
that the model uses for an implementation. This set is to be
interpreted as the **transitive closure** of the implementation's
dependencies, as declared by whoever prepares the configuration.

Example. If Lib-A depends on Core-X, and Core-X depends on
Runtime-Z, then Lib-A's declared dependency list in the configuration
must contain both `Core-X` and `Runtime-Z`.

Consequence: Beta does not build a dependency graph and does not
compute a transitive closure. A failure of `Runtime-Z` affects Lib-A
only if `Runtime-Z` is explicitly listed under Lib-A in
`implementation_dependencies`.

This is a deliberate limit. Expanding the declared list is the
responsibility of the configuration author, not of the engine.

### 1.4 What beta adds

- `implementation_dependencies`: a mapping from implementation labels
  to their declared transitive dependencies, in the configuration.
- `failure_scenario`: a description of which implementations and
  which dependencies fail, in the analysis request.
- A new metric `Impact_B+(d)` for a failure scenario `d`.
- A new capability relation `Capable_B+(c, d)` that uses
  `Available(p, d)` instead of `Implementation(p) != i`.

### 1.5 What beta does not do

- It does not model partial implementation failure.
- It does not discover dependencies automatically.
- It does not compute transitive closures.
- It does not model dynamic dependency changes over time.
- It does not model probabilistic failure.
- It does not prove security independence between implementations.
- It does not add a composite security score.

The two failure causes (implementation, dependency) are unified in a
single scenario model, but the two metrics (Impact_B and Impact_B+)
are kept separate for regression purposes.

---

## 2. Data model

### 2.1 Dependencies: `implementation_dependencies`
### 2.2 Failure scenario: `failure_scenario`

The failure scenario is part of the **analysis request**, not of the
configuration. It names:

```json
{
  "failure_scenario": {
    "failed_dependencies": ["common-crypto-core"],
    "failed_implementations": ["Lib-B"]
  }
}
```

Semantics:

· Both lists are optional. Missing lists are treated as empty.
· A name in failed_implementations must be a valid implementation
  label present in the configuration.
· A name in failed_dependencies must be a valid dependency
  identifier declared under implementation_dependencies (for at
  least one implementation).
· Duplicate names in a list have no additional effect.
· A scenario with both lists empty represents "no failure" and must
  yield Impact_B+(d) = 0.

2.3 Relationship between the two

The configuration says: which implementations depend on which
dependencies.

The scenario says: which implementations and dependencies fail in
this analysis.

The configuration does not fail. The scenario does.

---

3. Failure semantics

3.1 Affected implementations

For a failure scenario d, let F_I(d) be the set of implementation
labels named in d.failed_implementations, and F_D(d) the set of
dependency identifiers named in d.failed_dependencies. An
implementation i is affected by d if and only if it is named
in F_I(d) or it declares a dependency in F_D(d):

```
Affected(i, d) :=
    [ i ∈ F_I(d) ]
    ∨
    [ Dependencies(i) ∩ F_D(d) ≠ ∅ ]
```

where Dependencies(i) is the set declared under
implementation_dependencies[i], treated as empty if absent.

3.2 Properties of Affected

1. No double counting. If i is named in F_I(d) and one of
   its dependencies is named in F_D(d), Affected(i, d) is true
   once.
2. Dependency alone is sufficient. If i is not named in
   F_I(d) but declares a failed dependency, Affected(i, d) is
   true.
3. Independent implementations are unaffected. If i declares
   no dependencies in F_D(d) and is not named in F_I(d),
   Affected(i, d) is false.
4. Multiple dependencies: OR semantics. If i declares
   dependencies A and B, and only A fails, i is affected.
5. No declared dependencies. If implementation_dependencies is
   absent or i is not a key, Dependencies(i) = ∅.
6. Union of failure causes. The two causes are not prioritized
   and do not compose.

3.3 Available paths

```
Available(p, d) := ¬Affected(Implementation(p), d)
```

3.4 Capability under scenario d

```
Capable_B+(c, d) :=
    ∧_{r ∈ Requirements(c)}
        [ ∃ p ∈ Paths(r) : Available(p, d) ]
```

3.5 Impact under scenario d

```
Impact_B+(d) := |{ c ∈ Components : ¬Capable_B+(c, d) }| / N
```

3.6 Exposure in beta reports

Exposure remains a property of an implementation:

```
Exposure(i) :=
    |{ c ∈ Components :
         ∃ r ∈ Requirements(c),
         ∃ p ∈ Paths(r) : Implementation(p) = i }|
    / N
```

There is no Exposure_B+(d). The report lists Exposure(i) for each
implementation relevant to the scenario (named in F_I(d) or
declared under a dependency in F_D(d)). The list is informational
and is not combined into a single number.

---

4. Relationship to alpha metrics

4.1 Impact_B(i) is retained

```
Capable_B(c, i) :=
    ∧_{r ∈ Requirements(c)}
        [ ∃ p ∈ Paths(r) : Implementation(p) ≠ i ]

Impact_B(i) := |{ c : ¬Capable_B(c, i) }| / N
```

4.2 Regression invariant

For every configuration C and every implementation i present in
C:

```
Impact_B+( { failed_implementations: [i],
              failed_dependencies: [] } )
=
Impact_B(i)
```

4.3 Scenario with no failure

For a scenario with both lists empty:

```
Impact_B+(d) = 0
```

4.4 Combined scenario

If a scenario names both an implementation i and a dependency dep:

```
Affected(j, d) = (j = i) ∨ (dep ∈ Dependencies(j))
```

No priority is assigned between the two causes.

---

5. Validation rules

5.1 New error codes (configuration)

Code Trigger
IMPLEMENTATION_DEPENDENCIES_INVALID_TYPE implementation_dependencies is present but not an object.
IMPLEMENTATION_DEPENDENCIES_UNKNOWN_IMPLEMENTATION A key is not used by any component.
IMPLEMENTATION_DEPENDENCIES_INVALID_LIST A value is not a list.
IMPLEMENTATION_DEPENDENCIES_INVALID_NAME An element is not a valid non-empty string.
IMPLEMENTATION_DEPENDENCIES_DUPLICATE A dependency identifier appears twice under the same implementation.

5.2 New error codes (scenario)

Code Trigger
FAILURE_SCENARIO_INVALID_TYPE A scenario field is not a list of strings.
FAILURE_SCENARIO_UNKNOWN_IMPLEMENTATION failed_implementations names an unknown implementation.
FAILURE_SCENARIO_UNKNOWN_DEPENDENCY failed_dependencies names an unknown dependency.
FAILURE_SCENARIO_EMPTY_NAME A name is empty or whitespace-only.
FAILURE_SCENARIO_NON_STRING A name is not a string.

5.3 Backward compatibility

A configuration without implementation_dependencies is valid. A
scenario with both lists empty is valid. All v0.1.0 and
v0.2.0-alpha tests pass unchanged.

---

6. Test plan

6.1 Regression

· All 169 existing tests must pass.
· For every configuration in tests/fixtures/configs/ and every
  implementation i in it:
  ```
  Impact_B+( { failed_implementations: [i],
                failed_dependencies: [] } )
  =
  Impact_B(i)
  ```

6.2 Dependency semantics

Case Expected behavior
Scenario with empty lists Impact_B+ = 0
Dependency fails, implementation not named Affected iff it declares the dependency
Two dependencies, one fails Affected (OR)
Two dependencies, both fail Affected (once)
Named in failed_implementations and declares failed dependency Affected once
Duplicate names in scenario list No additional effect
Dependency declared under two implementations Both affected if it fails
Transitive dependency not declared Not affected

6.3 Validation

Case Error code
Unknown dependency in scenario FAILURE_SCENARIO_UNKNOWN_DEPENDENCY
Unknown implementation in scenario FAILURE_SCENARIO_UNKNOWN_IMPLEMENTATION
Empty name in scenario list FAILURE_SCENARIO_EMPTY_NAME
Non-string in scenario list FAILURE_SCENARIO_NON_STRING
Unknown implementation in deps IMPLEMENTATION_DEPENDENCIES_UNKNOWN_IMPLEMENTATION
Duplicate dependency IMPLEMENTATION_DEPENDENCIES_DUPLICATE
Empty or whitespace dependency IMPLEMENTATION_DEPENDENCIES_INVALID_NAME
Non-string dependency IMPLEMENTATION_DEPENDENCIES_INVALID_NAME

6.4 Invariants

The following invariants must hold for every valid configuration
and every valid scenario d:

· 0 ≤ Impact_B+(d) ≤ 1.
· Empty scenario → Impact_B+(d) = 0.
· For every i:
  ```
  Impact_B+( { failed_implementations: [i],
                failed_dependencies: [] } )
  =
  Impact_B(i)
  ```
  Both fields are written explicitly. A separate test checks that
  the loader's normalization of a missing scenario field matches an
  explicitly empty list.
· Monotonicity. Let F_I(d) and F_D(d) be the sets of
  implementation labels and dependency identifiers named by d. If
  d₁ and d₂ satisfy F_I(d₁) ⊆ F_I(d₂) and
  F_D(d₁) ⊆ F_D(d₂), then Impact_B+(d₁) ≤ Impact_B+(d₂).
· AND over requirements: a component with two requirements remains
  capable only if both requirements have at least one available path.

6.5 Edge cases

Case Expected
implementation_dependencies absent Treated as empty mapping
implementation_dependencies present but empty Same as absent
Implementation with empty dependency list No dependencies
failed_dependencies empty Only implementation failures apply
failed_implementations empty Only dependency failures apply
Unknown dependency Validation error
Mixed case (Core-X vs core-x) Treated as distinct

6.6 Combined failure test (explicit)

A configuration with three implementations, all used as alternative
paths for the same requirement of one component:

Implementation Dependencies
Lib-A Core-X
Lib-B Core-X
Lib-C Core-Y

Failure scenario: failed_dependencies = ["Core-X"],
failed_implementations = ["Lib-C"].

Expected:

· Lib-A is affected (depends on Core-X).
· Lib-B is affected (depends on Core-X).
· Lib-C is affected (named explicitly).
· No path is available.
· The component loses capability.
· Impact_B+(d) = 1.0.

---

7. Beta roadmap

Step Work
BETA-01 Dependency schema (implementation_dependencies)
BETA-02 Failure scenarios (failure_scenario)
BETA-03 Dependency-aware metrics (Available, Capable_B+, Impact_B+)
BETA-04 Regression and compatibility
BETA-05 New experiments

BETA-01 through BETA-04 are prerequisites for BETA-05.

---

8. What beta does not claim

· That dependencies listed in a configuration are exhaustive.
· That the absence of a declared dependency is evidence of
  independence.
· That the model represents security independence.
· That Impact_B+(d) measures security.
· That scenarios naming arbitrary combinations correspond to
  realistic failures.
· That transitive dependencies not declared are represented.

The model represents declared structural dependencies and
computes their consequences under declared failure scenarios.

---

9. Summary of decisions

Question Decision
Where dependencies are declared In the configuration, top-level
Where failure is declared In the scenario, at analysis time
Scenario shape Two optional lists
Direct vs transitive Declared list is the full transitive set
Case sensitivity Case-sensitive
Metrics retained Impact_B(i) unchanged; Impact_B+(d) added
Exposure for scenarios Not aggregated
Regression invariant Impact_B+ with only i named equals Impact_B(i)
Partial failure Out of scope
Dynamic dependencies Out of scope
Automatic discovery Out of scope
Security independence Out of scope
Composite score Out of scope
Two failure causes Unified in Affected; not prioritized

---

Specification draft (revised). No code changes are made until this
specification is reviewed and approved.

- Both lists are optional. Missing lists are treated as empty.
- A name in `failed_implementations` must be a valid implementation
  label present in the configuration.
- A name in `failed_dependencies` must be a valid dependency
  identifier declared under `implementation_dependencies`.
- Duplicate names in a list have no additional effect.
- A scenario with both lists empty represents "no failure" and must
  yield `Impact_B+(d) = 0`.

### 2.3 Relationship between the two

The configuration says: **which implementations depend on which
dependencies**. The scenario says: **which implementations and
dependencies fail in this analysis**.

---

## 3. Failure semantics

### 3.1 Affected implementations

For a scenario `d`, let `F_I(d)` be the set of implementation labels
named in `d.failed_implementations`, and `F_D(d)` the set of
dependency identifiers named in `d.failed_dependencies`:

```

Affected(i, d) :=
[ i ∈ F_I(d) ]
∨
[ Dependencies(i) ∩ F_D(d) ≠ ∅ ]

```

where `Dependencies(i)` is the set declared under
`implementation_dependencies[i]`, treated as empty if absent.

### 3.2 Properties of `Affected`

1. **No double counting.** A name and a dependency that both affect
   `i` yield `Affected(i, d) = true` once.
2. **Dependency alone is sufficient.**
3. **Independent implementations are unaffected.**
4. **Multiple dependencies: OR semantics.**
5. **No declared dependencies.** `Dependencies(i) = ∅`.
6. **Union of failure causes.** Not prioritized, not composed.

### 3.3 Available paths

```

Available(p, d) := ¬Affected(Implementation(p), d)

```

### 3.4 Capability under scenario `d`

```

Capable_B+(c, d) :=
∧_{r ∈ Requirements(c)}
[ ∃ p ∈ Paths(r) : Available(p, d) ]

```

### 3.5 Impact under scenario `d`

```

Impact_B+(d) := |{ c ∈ Components : ¬Capable_B+(c, d) }| / N

```

### 3.6 Exposure in beta reports

```

Exposure(i) :=
|{ c ∈ Components :
∃ r ∈ Requirements(c),
∃ p ∈ Paths(r) : Implementation(p) = i }|
/ N

```

No `Exposure_B+(d)`. Report lists `Exposure(i)` per relevant
implementation; not aggregated.

---

## 4. Relationship to alpha metrics

### 4.1 `Impact_B(i)` is retained

```

Impact_B(i) := |{ c : ¬Capable_B(c, i) }| / N

```

### 4.2 Regression invariant

For every `i`:

```

Impact_B+( { failed_implementations: [i],
failed_dependencies: [] } )
=
Impact_B(i)

```

### 4.3 Scenario with no failure

`Impact_B+(d) = 0`.

### 4.4 Combined scenario

```

Affected(j, d) = (j = i) ∨ (dep ∈ Dependencies(j))

```

No priority between causes.

---

## 5. Validation rules

### 5.1 New error codes (configuration)

| Code | Trigger |
|------|---------|
| `IMPLEMENTATION_DEPENDENCIES_INVALID_TYPE` | Not an object. |
| `IMPLEMENTATION_DEPENDENCIES_UNKNOWN_IMPLEMENTATION` | Key not used by any component. |
| `IMPLEMENTATION_DEPENDENCIES_INVALID_LIST` | Value not a list. |
| `IMPLEMENTATION_DEPENDENCIES_INVALID_NAME` | Element not a non-empty string. |
| `IMPLEMENTATION_DEPENDENCIES_DUPLICATE` | Duplicate dependency under same implementation. |

### 5.2 New error codes (scenario)

| Code | Trigger |
|------|---------|
| `FAILURE_SCENARIO_INVALID_TYPE` | Field not a list of strings. |
| `FAILURE_SCENARIO_UNKNOWN_IMPLEMENTATION` | Unknown implementation. |
| `FAILURE_SCENARIO_UNKNOWN_DEPENDENCY` | Unknown dependency. |
| `FAILURE_SCENARIO_EMPTY_NAME` | Empty or whitespace-only name. |
| `FAILURE_SCENARIO_NON_STRING` | Non-string name. |

### 5.3 Backward compatibility

Configurations without `implementation_dependencies` and scenarios
with empty lists remain valid. All existing tests pass.

---

## 6. Test plan

### 6.1 Regression

- All 169 existing tests pass.
- For every configuration and every implementation `i`:
```

Impact_B+( { failed_implementations: [i],
failed_dependencies: [] } )
=
Impact_B(i)

```

### 6.2 Dependency semantics

| Case | Expected |
|------|----------|
| Empty lists | `Impact_B+ = 0` |
| Dependency fails, implementation not named | Affected iff declared |
| Two dependencies, one fails | Affected (OR) |
| Two dependencies, both fail | Affected (once) |
| Named + failed dependency | Affected once |
| Duplicate names | No additional effect |
| Dependency under two implementations | Both affected |
| Transitive dependency not declared | Not affected |

### 6.3 Validation

| Case | Error |
|------|-------|
| Unknown dependency in scenario | `FAILURE_SCENARIO_UNKNOWN_DEPENDENCY` |
| Unknown implementation | `FAILURE_SCENARIO_UNKNOWN_IMPLEMENTATION` |
| Empty name | `FAILURE_SCENARIO_EMPTY_NAME` |
| Non-string | `FAILURE_SCENARIO_NON_STRING` |
| Unknown impl in deps | `IMPLEMENTATION_DEPENDENCIES_UNKNOWN_IMPLEMENTATION` |
| Duplicate dep | `IMPLEMENTATION_DEPENDENCIES_DUPLICATE` |
| Empty/whitespace dep | `IMPLEMENTATION_DEPENDENCIES_INVALID_NAME` |
| Non-string dep | `IMPLEMENTATION_DEPENDENCIES_INVALID_NAME` |

### 6.4 Invariants

- `0 ≤ Impact_B+(d) ≤ 1`.
- Empty scenario → `Impact_B+(d) = 0`.
- For every `i`:
```

Impact_B+( { failed_implementations: [i],
failed_dependencies: [] } )
=
Impact_B(i)

```
- **Monotonicity.** If `F_I(d₁) ⊆ F_I(d₂)` and `F_D(d₁) ⊆ F_D(d₂)`,
  then `Impact_B+(d₁) ≤ Impact_B+(d₂)`.
- AND over requirements.

### 6.5 Edge cases

| Case | Expected |
|------|----------|
| `implementation_dependencies` absent | Empty mapping |
| Present but empty | Same as absent |
| Empty dependency list | No dependencies |
| `failed_dependencies` empty | Only impl failures apply |
| `failed_implementations` empty | Only dep failures apply |
| Unknown dependency | Validation error |
| Mixed case | Distinct |

### 6.6 Combined failure test (explicit)

| Implementation | Dependencies |
|----------------|--------------|
| Lib-A | Core-X |
| Lib-B | Core-X |
| Lib-C | Core-Y |

Scenario: `failed_dependencies = ["Core-X"]`,
`failed_implementations = ["Lib-C"]`.

Expected: Lib-A, Lib-B, Lib-C all affected. No path available.
Component loses capability. `Impact_B+(d) = 1.0`.

---

## 7. Beta roadmap

| Step | Work |
|------|------|
| BETA-01 | Dependency schema |
| BETA-02 | Failure scenarios |
| BETA-03 | Dependency-aware metrics |
| BETA-04 | Regression and compatibility |
| BETA-05 | New experiments |

---

## 8. What beta does not claim

- That dependencies listed are exhaustive.
- That absence of a declared dependency is evidence of independence.
- That the model represents security independence.
- That `Impact_B+(d)` measures security.
- That scenarios correspond to realistic failures.
- That undeclared transitive dependencies are represented.

The model represents **declared structural dependencies** under
**declared failure scenarios**.

---

## 9. Summary of decisions

| Question | Decision |
|----------|----------|
| Where dependencies are declared | Configuration, top-level |
| Where failure is declared | Scenario, at analysis time |
| Scenario shape | Two optional lists |
| Direct vs transitive | Declared list is the full set |
| Case sensitivity | Case-sensitive |
| Metrics retained | `Impact_B(i)` + `Impact_B+(d)` |
| Exposure for scenarios | Not aggregated |
| Regression invariant | Single-impl scenario equals `Impact_B(i)` |
| Partial failure | Out of scope |
| Dynamic dependencies | Out of scope |
| Automatic discovery | Out of scope |
| Security independence | Out of scope |
| Composite score | Out of scope |
| Two failure causes | Unified, not prioritized |

---

*Specification draft (revised). No code changes are made until this
specification is reviewed and approved.*
