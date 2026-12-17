# CryptoDiversity v0.2.0 — Implementation Paths Specification

**Path-Aware Implementation Resilience**

Version: v0.2.0-alpha (specification)
Status: Draft specification
Date: 2026-12-10
Author: Samir Baladi

---

## 1. Motivation and scope

CryptoDiversity v0.1.0 separated two axes of cryptographic dependency:

- **Type A**: mathematical assumption family (LAT, COD, HASH).
- **Type B**: software implementation (builds, libraries, artifacts).

In v0.1.0, Type B is limited by a modeling assumption: a component
assigned to implementation `i` loses all capability if `i` fails.
Consequently:

```

Exposure(i) = Impact_B(i)    (v0.1.0, by construction)

```

This equality is a **modeling limit**, not a conceptual identity. It
holds because no alternative implementation paths are modeled.

v0.2.0 breaks this equality by representing **implementation paths**:
multiple software implementations of the same required function. The
central question becomes:

> Can two configurations with identical Exposure have different
> Impact_B, because their alternative implementation paths differ?

The answer should be "yes" in v0.2.0, and the difference should be
computable from the configuration, not assumed.

### 1.1 What v0.2.0 does

- Introduces `implementation_paths` at the **requirement level**.
- Redefines `Impact_B(i)` using path-aware capability.
- Adds one metric: **Implementation Resilience** `R(i) = 1 - Impact_B(i)`.
- Keeps all v0.1.0 metrics unchanged.
- Preserves full backward compatibility with v0.1.0 configurations.

### 1.2 What v0.2.0 does not do

- Does not scale to hundreds of components.
- Does not add dozens of algorithms to the taxonomy.
- Does not introduce a composite security index.
- Does not model shared dependency failures (deferred to D-006).
- Does not claim that two libraries are independent; independence
  requires additional information beyond this specification.

---

## 2. Data model

### 2.1 Location of `implementation_paths`

`implementation_paths` is declared at the **requirement level**, inside
each requirement of each component. It is optional.

Rationale: capability is a property of a required function (`kem`,
`sig`), not of a component in the abstract. A component may require both
`kem` and `sig`, and the two may have different implementation paths.

### 2.2 Shape

```json
{
  "components": [
    {
      "id": "A",
      "primary_requirement": "kem",
      "primary_family": "LAT",
      "primary_family_rationale": "...",
      "implementation": "Library-A",
      "requirements": [
        {
          "function": "kem",
          "primary": ["ML-KEM"],
          "substitutes": ["HQC"],
          "implementation_paths": [
            {
              "algorithm": "ML-KEM",
              "implementation": "Library-A"
            },
            {
              "algorithm": "ML-KEM",
              "implementation": "Library-B"
            },
            {
              "algorithm": "HQC",
              "implementation": "Library-C"
            }
          ]
        },
        {
          "function": "sig",
          "primary": ["ML-DSA"],
          "substitutes": []
        }
      ]
    }
  ]
}
```

2.3 Field semantics

Field Level Required Meaning
implementation component Yes (for v0.1.0 compat) Primary implementation of the component.
implementation_paths requirement No Valid implementation paths for this requirement.

Each path is a pair (algorithm, implementation). The algorithm must
be one of the algorithms already declared in primary or substitutes
for that requirement. A path that names an algorithm not declared in the
requirement is invalid (see Section 4).

2.4 Path validity

A path p = (algorithm, implementation) is valid for requirement r
if and only if:

1. algorithm(p) belongs to primary(r) ∪ substitutes(r).
2. function(algorithm(p)) matches function(r). If it does not, this
   is ALGORITHM_FUNCTION_MISMATCH and the configuration is invalid.
3. implementation(p) is a non-empty string.

No further validity conditions are imposed in v0.2.0. In particular,
v0.2.0 does not model:

· shared dependencies between implementations (deferred to D-006),
· build artifacts within an implementation (deferred to v0.2.1+),
· version constraints on implementations.

---

## 3. Backward compatibility

### 3.1 Normalization rule

Every v0.1.0 configuration must be interpreted in v0.2.0 as a
configuration with **exactly one implementation path per requirement**.

When `implementation_paths` is absent for a requirement `r` of a
component `c`:

1. The component-level `implementation` value is used.
2. The value is inherited by all paths of `r`.
3. No alternative implementation paths are created.
4. Exposure and Impact_B match v0.1.0 results exactly.

### 3.2 Normalization is internal

The normalization is performed inside the loader and metric
implementations. Users are **not** required to modify existing JSON
files. A v0.1.0 configuration remains valid and produces the same
metrics in v0.2.0.

### 3.3 Formal statement

Let `c` be a component with `implementation = I` and requirement `r`
without `implementation_paths`. After normalization:

```

Paths(r) = { (algorithm(p), I) : p ∈ primary(r) ∪ substitutes(r) }

```

This is a set of paths, all sharing the same implementation `I`.

---

## 4. Validity rules

The following rules extend the v0.1.0 validation layer. All v0.1.0
error codes remain in force.

### 4.1 New error codes

| Code | Trigger |
|------|---------|
| `IMPLEMENTATION_PATHS_EMPTY` | `implementation_paths` is present but empty. |
| `IMPLEMENTATION_PATH_MISSING_ALGORITHM` | A path lacks the `algorithm` field. |
| `IMPLEMENTATION_PATH_MISSING_IMPLEMENTATION` | A path lacks the `implementation` field. |
| `IMPLEMENTATION_PATH_UNKNOWN_ALGORITHM` | A path's `algorithm` is not in `primary ∪ substitutes` for that requirement. |
| `IMPLEMENTATION_PATH_DUPLICATE` | Two paths share the same `(algorithm, implementation)` pair. |
| `IMPLEMENTATION_PATH_FUNCTION_MISMATCH` | A path's `algorithm` has a function different from `function(r)`. |

### 4.2 Interaction with existing codes

`ALGORITHM_FUNCTION_MISMATCH` (from v0.1.0) still applies to the
declared algorithms of a requirement. The new
`IMPLEMENTATION_PATH_FUNCTION_MISMATCH` applies to the algorithms named
inside `implementation_paths`.

A configuration is valid if and only if all v0.1.0 rules and all v0.2.0
rules pass.

---

## 5. Metrics

### 5.1 Notational conventions

For a configuration with `N` components:

- `Requirements(c)` = the set of requirements of component `c`.
- `Paths(r)` = the set of valid implementation paths for requirement `r`
  (after normalization, see Section 3).
- `Implementation(p)` = the implementation named by path `p`.
- `Algorithm(p)` = the algorithm named by path `p`.

### 5.2 Exposure

`Exposure(i)` is the fraction of components that depend, in at least one
requirement, on at least one path whose implementation is `i`.

```

Exposure(i) =
|{ c ∈ Components :
∃ r ∈ Requirements(c),
∃ p ∈ Paths(r) :
Implementation(p) = i }|
/ N

```

This is a **counting** metric: it counts components that *depend* on `i`,
not components that *lose capability* if `i` fails.

### 5.3 Capability under implementation failure

A component `c` is **capable under failure of implementation `i`** if
and only if, for every requirement `r` of `c`, there exists at least one
valid path `p` in `Paths(r)` whose implementation is not `i`.

```

Capable_B(c, i) :=
∧_{r ∈ Requirements(c)}
[ ∃ p ∈ Paths(r) : Implementation(p) ≠ i ]

```

This is a conjunction over all requirements. A component that requires
both `kem` and `sig` remains capable only if both requirements have at
least one non-`i` path.

### 5.4 Impact_B

`Impact_B(i)` is the fraction of components that lose required capability
if implementation `i` fails.

```

Impact_B(i) =

|{ c ∈ Components : ¬Capable_B(c, i) }|
/ N

```

### 5.5 Implementation Resilience

`R(i)` is the fraction of components that retain required capability
if implementation `i` fails.

```

R(i) = 1 − Impact_B(i)

```

`R(i)` is not a new independent quantity; it is a monotone re-expression
of `Impact_B(i)`. It is reported separately because, in the v0.2.0
narrative, *resilience* is the quantity of interest and *impact* is its
complement.

### 5.6 Unchanged metrics

The following metrics are **not** modified in v0.2.0:

- `HHI` (Primary-Family Concentration)
- `Impact(f)` (Family Failure Impact) for each family `f`

Type A analysis is entirely unchanged. Type B analysis is extended only
as described above.

---

## 6. Invariants

The following invariants must hold for every valid configuration and
every implementation `i`:

### 6.1 Range

```

0 ≤ Impact_B(i) ≤ 1
0 ≤ Exposure(i) ≤ 1
0 ≤ R(i) ≤ 1

```

### 6.2 Consistency

```

R(i) = 1 − Impact_B(i)

```

### 6.3 Impact bounded by Exposure

```

Impact_B(i) ≤ Exposure(i)

```

**Why this matters.** A component cannot lose capability because of the
failure of an implementation it does not depend on. If `Impact_B(i) >
Exposure(i)`, the implementation of `Impact_B` or `Exposure` is wrong.

This invariant is **checked at runtime** by the test suite and by an
assertion in the metric implementation.

### 6.4 v0.1.0 degeneracy

For any configuration that contains no `implementation_paths`, and for
every implementation `i`:

```

Exposure(i) = Impact_B(i)

```

This is the v0.1.0 equality, restored as a special case. It must hold
exactly, not approximately.

### 6.5 Monotonicity of Resilience

If configuration `C₁` has, for every requirement, a superset of the
paths of configuration `C₂`, then for every `i`:

```

R_{C₁}(i) ≥ R_{C₂}(i)

```

Adding implementation paths never decreases resilience.

---

## 7. Failure model

v0.2.0 distinguishes three failure types. They are modeled **separately**
and are **not** mixed into a single calculation.

### 7.1 Algorithm failure

A failure of an algorithm (e.g., ML-KEM broken). Handled entirely within
Type A, as in v0.1.0. Does not interact with `implementation_paths`.

### 7.2 Implementation failure

A failure of a specific implementation (e.g., Library-A unavailable).
Handled within Type B, using the `Capable_B` and `Impact_B` definitions
above.

The failure is assumed to be **total for that implementation**: every
path whose `implementation` equals `i` becomes unavailable. This is the
v0.2.0 modeling assumption. Partial failures (some functions of `i`
unaffected) are deferred to D-005.

### 7.3 Shared dependency failure

A failure of a dependency shared between multiple implementations (e.g.,
a common transitive dependency). **Not modeled in v0.2.0.** Deferred to
D-006.

### 7.4 Separation principle

The three failure types are computed independently and are reported
separately. No combined failure scenario is modeled in v0.2.0.

---

## 8. Test plan

### 8.1 Unit tests for the data model

- Valid `implementation_paths` parse correctly.
- Invalid `implementation_paths` produce the correct error codes
  (Section 4.1).
- Duplicate paths are rejected.
- Paths with unknown algorithms are rejected.
- Paths with function mismatches are rejected.

### 8.2 Unit tests for normalization

- A v0.1.0 configuration (no `implementation_paths`) normalizes to a
  single path per requirement.
- The inherited implementation equals the component-level
  `implementation`.
- No alternative paths are created.

### 8.3 Unit tests for metrics

- `Exposure(i)` counts components with at least one path through `i`.
- `Impact_B(i)` counts components that lose capability if `i` fails.
- `R(i) = 1 − Impact_B(i)`.
- The invariant `Impact_B(i) ≤ Exposure(i)` holds for all tested
  configurations.

### 8.4 Invariant tests

- Range: `0 ≤ Impact_B(i) ≤ 1`, `0 ≤ Exposure(i) ≤ 1`, `0 ≤ R(i) ≤ 1`.
- Consistency: `R(i) = 1 − Impact_B(i)`.
- Impact bounded by Exposure: `Impact_B(i) ≤ Exposure(i)`.
- v0.1.0 degeneracy: any configuration without `implementation_paths`
  satisfies `Exposure(i) = Impact_B(i)` for every `i`.
- Monotonicity: adding paths never decreases `R(i)`.

### 8.5 Edge cases

| Case | Expected behavior |
|------|-------------------|
| Requirement with empty `implementation_paths` | `IMPLEMENTATION_PATHS_EMPTY` |
| Path with `algorithm` not in `primary ∪ substitutes` | `IMPLEMENTATION_PATH_UNKNOWN_ALGORITHM` |
| Path with `implementation` empty string | `IMPLEMENTATION_PATH_MISSING_IMPLEMENTATION` |
| Two paths with same `(algorithm, implementation)` | `IMPLEMENTATION_PATH_DUPLICATE` |
| Component with two requirements, one fully dependent on `i`, one with alternative | Component capable under failure of `i` (the AND is satisfied) |
| Component with two requirements, both fully dependent on `i` | Component **not** capable under failure of `i` |
| Implementation `i` used by no component | `Exposure(i) = 0`, `Impact_B(i) = 0` |
| All paths use the same implementation `i` | `Exposure(i) = 1`, `Impact_B(i) = 1` |
| Single path per requirement, one per implementation | `Exposure(i) = Impact_B(i)` for every `i` |

### 8.6 Regression tests

- All v0.1.0 tests must pass without modification.
- All v0.1.0 fixture configurations must produce the same metrics as in
  v0.1.0.

---

## 9. Migration from v0.1.0

No migration is required for users. The normalization rule
(Section 3.1) is applied internally.

For developers, the migration consists of:

1. Adding `implementation_paths` to the `Requirement` dataclass
   (optional, default empty).
2. Implementing the normalization step in `load_config`.
3. Extending `validate_config` with the new error codes.
4. Replacing the `Impact_B` implementation with the path-aware
   definition.
5. Adding `Implementation Resilience` as `R(i) = 1 - Impact_B(i)`.
6. Adding invariant checks (`Impact_B(i) ≤ Exposure(i)`) as runtime
   assertions and as tests.

---

## 10. Open questions

The following questions are **explicitly deferred** and are not
addressed in v0.2.0:

1. **Shared dependencies.** Two implementations may share a common
   transitive dependency. v0.2.0 treats them as independent. Modeling
   shared dependencies is deferred to D-006 and to v0.3.0
   (Dependency Correlation).

2. **Partial implementation failures.** v0.2.0 assumes that a failure of
   implementation `i` makes all paths through `i` unavailable. Partial
   failures are deferred to D-005.

3. **Build artifact scope.** v0.2.0 operates at the implementation level,
   not at the build artifact level. Build artifact scope is deferred.

4. **Version constraints.** Implementations have no version in v0.2.0.

5. **Quantitative independence.** Two implementations are treated as
   independent for the purposes of `Capable_B`. This is a modeling
   assumption, not a security claim.

6. **Composite indices.** No composite security index is added in
   v0.2.0.

---

## 11. Summary of v0.2.0 decisions

| Question | Decision |
|----------|----------|
| Location of paths | Requirement level |
| Backward compatibility | Keep `implementation`; add `implementation_paths` optionally |
| Impact_B definition | AND over all requirements of a component |
| New metric | `R(i) = 1 − Impact_B(i)` |
| Failure types | Separated: algorithm, implementation, shared dependency |
| Shared dependency modeling | Deferred to D-006 and v0.3.0 |
| Partial failure modeling | Deferred to D-005 |
| Composite index | Not added in v0.2.0 |

---

*Specification draft. No code changes are made until this specification
is reviewed and approved.*
