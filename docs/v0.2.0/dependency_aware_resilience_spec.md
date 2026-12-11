# CryptoDiversity v0.2.0-beta — Dependency-Aware Resilience Specification

**Feature:** Shared dependency representation and Dependency-Aware Resilience
**Version:** v0.2.0-beta (specification)
**Status:** Draft specification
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

### 1.3 What beta adds

- `implementation_dependencies`: a mapping from implementation labels
  to their declared transitive dependencies, in the configuration.
- `failure_scenario`: a description of which implementations and
  which dependencies fail, in the analysis request.
- A new metric `Impact_B+(d)` for a failure scenario `d`.
- A new capability relation `Capable_B+(c, d)` that uses
  `Available(p, d)` instead of `Implementation(p) != i`.

### 1.4 What beta does not do

- It does not model partial implementation failure.
- It does not discover dependencies automatically.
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

At the **top level** of the configuration, an optional mapping from
implementation labels to a list of dependency identifiers:

```json
{
  "id": "config-id",
  "description": "...",
  "implementation_dependencies": {
    "Lib-A": ["common-crypto-core"],
    "Lib-B": ["common-crypto-core"],
    "Lib-C": ["independent-runtime"]
  },
  "components": [ ... ]
}
```

Semantics:

· A key names an implementation label used by at least one component.
· A value is a list of dependency identifiers (non-empty strings).
· An implementation not present as a key has no declared dependencies.
· An implementation with an empty list has no declared dependencies.
· Dependencies are structural statements: "this implementation
  relies on that dependency".
· Dependencies are not security claims. Two implementations that
  share a dependency are structurally coupled in the model. Whether
  they are coupled in reality is outside the model.

2.2 Failure scenario: failure_scenario

The failure scenario is part of the analysis request, not of the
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


## 3. Failure semantics

### 3.1 Affected implementations

For a failure scenario `d`, an implementation `i` is **affected** if
and only if it is named in `d.failed_implementations` or it declares
a dependency that is named in `d.failed_dependencies`:

```

Affected(i, d) :=
[ i ∈ d.failed_implementations ]
∨
[ Dependencies(i) ∩ d.failed_dependencies ≠ ∅ ]

```

where `Dependencies(i)` is the set declared under
`implementation_dependencies[i]`, treated as empty if absent.

### 3.2 Properties of `Affected`

The following properties are part of the specification and must be
tested.

1. **No double counting.** If `i` is named in
   `d.failed_implementations` and one of its dependencies is named in
   `d.failed_dependencies`, `Affected(i, d)` is true once. It is not
   "twice affected". The boolean result is what matters.

2. **Dependency alone is sufficient.** If `i` is not named in
   `d.failed_implementations` but declares a failed dependency,
   `Affected(i, d)` is true. Listing an implementation explicitly is
   not required when a dependency it relies on fails.

3. **Independent implementations are unaffected.** If `i` declares
   no dependencies in `d.failed_dependencies` and is not named in
   `d.failed_implementations`, `Affected(i, d)` is false.

4. **Multiple dependencies: OR semantics.** If `i` declares
   dependencies `A` and `B`, and only `A` fails, `i` is affected. The
   failure of one declared dependency is sufficient; no AND across
   dependencies is used.

5. **No declared dependencies.** If `implementation_dependencies` is
   absent or `i` is not a key, `Dependencies(i) = ∅`. Only
   `d.failed_implementations` can affect `i`.

### 3.3 Available paths

A path `p` in requirement `r` is **available** under scenario `d` if
its implementation is not affected:

```

Available(p, d) := ¬Affected(Implementation(p), d)

```

### 3.4 Capability under scenario `d`

A component `c` is **capable** under scenario `d` if every
requirement of `c` has at least one available path:

```

Capable_B+(c, d) :=
∧_{r ∈ Requirements(c)}
[ ∃ p ∈ Paths(r) : Available(p, d) ]

```

This is the same AND-over-requirements structure as
`Capable_B(c, i)` in alpha. Only the availability predicate has
changed.

### 3.5 Impact under scenario `d`

```

Impact_B+(d) := |{ c ∈ Components : ¬Capable_B+(c, d) }| / N

```

### 3.6 Exposure under scenario `d` (informational)

Exposure remains a property of an implementation, not of a scenario:

```

Exposure(i) :=
|{ c ∈ Components :
∃ r ∈ Requirements(c),
∃ p ∈ Paths(r) : Implementation(p) = i }|
/ N

```

It is reported alongside `Impact_B+(d)` for interpretive purposes.
The two are not combined into a single number.

---

## 4. Relationship to alpha metrics

### 4.1 `Impact_B(i)` is retained

The alpha metric `Impact_B(i)` — impact of failure of a single
implementation `i` — is retained in beta. Its definition does not
change:

```

Capable_B(c, i) :=
∧_{r ∈ Requirements(c)}
[ ∃ p ∈ Paths(r) : Implementation(p) ≠ i ]

Impact_B(i) := |{ c : ¬Capable_B(c, i) }| / N

```

### 4.2 Regression invariant

For every configuration `C` and every implementation `i` present in
`C`:

```

Impact_B+( { failed_implementations: [i],
failed_dependencies: [] } )
=
Impact_B(i)

```

That is: a failure scenario that names only `i` and no dependency
must produce the same value as the alpha metric. This is the primary
regression invariant of beta.

The invariant relies on the semantics of `Affected` when no
dependencies fail: `Affected(j, d) = (j = i)` for every
implementation `j`, which reduces `Available(p, d)` to
`Implementation(p) ≠ i`, matching alpha.

### 4.3 Scenario with no failure

For a scenario with both lists empty:

```

Capable_B+(c, d) = True for every component c
Impact_B+(d) = 0

```

The model reports no impact when nothing fails. This is checked as an
invariant.

### 4.4 Scenario that combines implementation and dependency failure

If a scenario names both an implementation `i` and a dependency `dep`
that `i` relies on, the result is the union of the affected sets:

```

Affected(j, d) = (j = i) ∨ (dep ∈ Dependencies(j))

```

No priority is assigned between the two causes. The component loses
capability if either cause makes every path of some requirement
unavailable.

---

## 5. Validation rules

The following rules extend the v0.1.0 and v0.2.0-alpha validation
layers. All existing error codes remain in force.

### 5.1 New error codes (configuration)

| Code | Trigger |
|------|---------|
| `IMPLEMENTATION_DEPENDENCIES_INVALID_TYPE` | `implementation_dependencies` is present but not an object. |
| `IMPLEMENTATION_DEPENDENCIES_UNKNOWN_IMPLEMENTATION` | A key in `implementation_dependencies` is not used by any component. |
| `IMPLEMENTATION_DEPENDENCIES_INVALID_LIST` | A value in `implementation_dependencies` is not a list. |
| `IMPLEMENTATION_DEPENDENCIES_EMPTY_NAME` | A dependency identifier in `implementation_dependencies` is empty. |
| `IMPLEMENTATION_DEPENDENCIES_DUPLICATE` | A dependency identifier appears twice under the same implementation. |

### 5.2 New error codes (scenario)

| Code | Trigger |
|------|---------|
| `FAILURE_SCENARIO_UNKNOWN_IMPLEMENTATION` | `failed_implementations` names an implementation not present in the configuration. |
| `FAILURE_SCENARIO_UNKNOWN_DEPENDENCY` | `failed_dependencies` names a dependency not declared under any implementation. |
| `FAILURE_SCENARIO_INVALID_TYPE` | A scenario field is not a list of strings. |

### 5.3 Backward compatibility

A configuration without `implementation_dependencies` is valid. A
scenario with both lists empty is valid. In both cases, all v0.1.0
and v0.2.0-alpha tests pass unchanged.

---

## 6. Test plan

### 6.1 Regression

- All 169 existing tests must pass.
- For every configuration in `tests/fixtures/configs/` and every
  implementation `i` in it:
  `Impact_B+({failed_implementations: [i], failed_dependencies: []})
   = Impact_B(i)`.

### 6.2 Dependency semantics

| Case | Expected behavior |
|------|-------------------|
| Scenario with empty lists | `Impact_B+ = 0` |
| Implementation not declared, dependency fails | Implementation affected only if it declares the dependency |
| Implementation declares two dependencies, one fails | Implementation affected (OR) |
| Implementation declares two dependencies, both fail | Implementation affected (once) |
| Implementation named in `failed_implementations` and declares a failed dependency | Affected once (no double counting) |
| Duplicate names in a scenario list | No additional effect |

### 6.3 Validation

| Case | Error code |
|------|-----------|
| Unknown dependency in scenario | `FAILURE_SCENARIO_UNKNOWN_DEPENDENCY` |
| Unknown implementation in scenario | `FAILURE_SCENARIO_UNKNOWN_IMPLEMENTATION` |
| Unknown implementation in `implementation_dependencies` | `IMPLEMENTATION_DEPENDENCIES_UNKNOWN_IMPLEMENTATION` |
| Duplicate dependency under same implementation | `IMPLEMENTATION_DEPENDENCIES_DUPLICATE` |
| Empty dependency identifier | `IMPLEMENTATION_DEPENDENCIES_EMPTY_NAME` |

### 6.4 Invariants

The following invariants must hold for every valid configuration
and every valid scenario `d`:

- `0 ≤ Impact_B+(d) ≤ 1`.
- Empty scenario → `Impact_B+(d) = 0`.
- For every `i`: `Impact_B+({failed_implementations: [i]}) =
  Impact_B(i)`.
- Monotonicity under scenario extension: if `d₁ ⊆ d₂` (as sets of
  failed names), then `Impact_B+(d₁) ≤ Impact_B+(d₂)`.
- AND over requirements: a component with two requirements remains
  capable only if both requirements have at least one available path.

### 6.5 Edge cases

| Case | Expected |
|------|----------|
| `implementation_dependencies` absent | Treated as empty mapping |
| `implementation_dependencies` present but empty | Same as absent |
| Implementation with empty dependency list | No dependencies |
| `failed_dependencies` empty | Only implementation failures apply |
| `failed_implementations` empty | Only dependency failures apply |
| Dependency named but not declared by any implementation | Validation error |

---

## 7. Beta roadmap

| Step | Work |
|------|------|
| BETA-01 | Dependency schema (`implementation_dependencies`) |
| BETA-02 | Failure scenarios (`failure_scenario`) |
| BETA-03 | Dependency-aware metrics (`Available`, `Capable_B+`, `Impact_B+`) |
| BETA-04 | Regression and compatibility (169 alpha tests + regression invariant) |
| BETA-05 | New experiments (reproduce D-006 inside the engine; additional scenarios) |

BETA-01 through BETA-04 are prerequisites for BETA-05. No new
experiments are designed until the engine passes regression.

---

## 8. What beta does not claim

- That dependencies listed in a configuration are exhaustive.
- That the absence of a declared dependency is evidence of
  independence.
- That the model represents security independence.
- That `Impact_B+(d)` measures security.
- That scenarios naming arbitrary combinations of implementations and
  dependencies correspond to realistic failures.

The model represents **declared structural dependencies** and
computes their consequences under **declared failure scenarios**. It
does not discover dependencies, prove independence, or predict
failures.

---

## 9. Summary of decisions

| Question | Decision |
|----------|----------|
| Where dependencies are declared | In the configuration, top-level |
| Where failure is declared | In the scenario, at analysis time |
| Scenario shape | Two optional lists |
| Metrics retained | `Impact_B(i)` unchanged; `Impact_B+(d)` added |
| Regression invariant | `Impact_B+` with only `i` named equals `Impact_B(i)` |
| Partial failure | Out of scope |
| Dynamic dependencies | Out of scope |
| Automatic discovery | Out of scope |
| Security independence | Out of scope |
| Composite score | Out of scope |
| Two failure causes | Unified in `Affected`; not prioritized |

---

*Specification draft. No code changes are made until this
specification is reviewed and approved.*
