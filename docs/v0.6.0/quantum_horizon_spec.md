# CryptoDiversity v0.6.0 — Quantum Resource Exposure Specification

**Version:** 0.6.0-draft
**Status:** V6-01 deliverable
**Date:** 2026-12-12
**Builds on:** v0.5.0 (DOI 10.5281/zenodo.25087474)
**Depends on:** `resource_model.md` (V6-01)

---

## 0. Governing principle (inherited)

This specification inherits the governing principle of `resource_model.md`:

> **The absence of evidence is not a zero value. Published estimates are
> not claims of actual breakability.**

Every definition below must satisfy this principle. Where the principle
and a simpler formula conflict, the principle wins.

---

## 1. Motivation

v0.1.0–v0.5.0 measure **structural diversity**: family composition,
implementation distribution, declared correlation, and overlap in shared
failure units. None of these metrics asks:

> *How exposed is a configuration to a quantum attack whose resource
> requirements are estimated in the published literature?*

v0.6.0 asks this question with the same determinism that governs every
prior version: no probabilities, no timelines, no claims about hardware.
Only declared budgets and published estimates.

---

## 2. Research question

> **Can quantum attack resource estimates reveal cryptographic exposure
> dimensions that structural diversity metrics cannot capture?**

The question is not "when will X be broken". It is: "given a published
resource estimate and a declared attack budget, does a configuration have
components whose algorithms are within that budget?"

---

## 3. Key distinctions (recap from `resource_model.md`)

| Concept | Computable? | In scope? |
|---|---|---|
| Resource estimate | ✅ from literature | ✅ |
| Resource requirement | ✅ under a stated assumption set | ✅ |
| Quantum availability horizon | ❌ requires hardware model | ❌ |
| Probability of quantum computer | ❌ | ❌ |

v0.6.0 uses only resource estimates and declared budgets. It does not
predict timelines, hardware availability, or breakability.

---

## 4. Definitions

### 4.1 Attack resource vector

For an algorithm `X`, a **resource vector** `R(X)` is a tuple:

```

R(X) = (logical_qubits?, t_depth?, t_count?, max_qubits_per_gate?)

```

Each dimension is optional. The vector is accompanied by:

- `assumption_set`: the assumptions under which the estimate was derived.
- `source`: the identifier of the source (from `resource_model.md`).

### 4.2 Attack budget vector

The analyst declares a **budget vector** `R_budget`:

```

R_budget = (Q_max, D_max, T_max, G_max, ...)

```

The budget is declared by the analyst. The tool does not infer it. A
budget may omit dimensions that the analyst is not willing to constrain.

### 4.3 Comparability precondition

> **A comparison between `R(X)` and `R_budget` is permitted only if all
> of the following hold:**
>
> 1. **Same relevant assumption set.** The `assumption_set` of `R(X)`
>    and the analyst's declared assumptions are identical in the
>    dimensions that matter for the comparison (error-correction scheme,
>    physical error rate, architecture, T-gate synthesis, etc.).
> 2. **Same units and definitions.** `logical_qubits` means the same
>    thing in both; `t_depth` means the same thing in both.
> 3. **Values available in both.** For every dimension `d` present in
>    `R(X)` and also constrained in `R_budget`, both must provide a
>    numeric value.
> 4. **Same algorithm and parameter level.** The estimate for `X` must
>    target the parameter set used in the configuration (e.g., ML-KEM-768
>    vs ML-KEM-1024), not a different parameter set.

If any of these conditions fails, the result of the comparison is
`not_comparable` (see Section 5). No substitution, no zero-padding, no
extrapolation is permitted.

### 4.4 Vector comparison

The comparison `R(X) ≼ R_budget` holds if and only if, for **every
dimension `d` that is present in both `R(X)` and `R_budget`**:

```

R(X)[d] ≤ R_budget[d]

```

Dimensions present in only one of the two vectors are **not** compared.
They are not treated as zero. They are not used to weaken or strengthen
the comparison.

**Important**: `max_qubits_per_gate` is a conditional dimension. If it is
absent from either vector, it is not compared. If present in both, it is
compared like the others.

---


### 4.4.1 Partial-dimension comparison

When the budget contains fewer dimensions than the estimate:

- Only the dimensions present in **both** are compared.
- Dimensions present in the estimate but absent from the budget are
  **not compared**. They are not treated as "within budget" or
  "exceeds budget".
- The result (`within_budget` or `exceeds_budget`) is based **only**
  on the common dimensions.

This means a component can be `exceeds_budget` on `logical_qubits`
alone, even if `t_depth` and `t_count` are not constrained by the
budget. The report must surface this: the reader should know that the
result is partial.

**Future work**: v0.6.1+ may add a `compared_dimensions` field to
`QuantumExposureComponent` to record which dimensions were used.
## 5. Comparison outcomes (three-valued)

For each component `c` in a configuration with `N` components:

```

outcome(c, R_budget) ∈ {within_budget, exceeds_budget, not_comparable}

```

### 5.1 within_budget

`outcome(c, R_budget) = within_budget` iff:

- all comparability preconditions in Section 4.3 hold, **and**
- `R(X_c) ≼ R_budget` per Section 4.4.

### 5.2 exceeds_budget

`outcome(c, R_budget) = exceeds_budget` iff:

- all comparability preconditions in Section 4.3 hold, **and**
- there exists at least one dimension `d` present in both `R(X_c)` and
  `R_budget` such that `R(X_c)[d] > R_budget[d]`.

### 5.3 not_comparable

`outcome(c, R_budget) = not_comparable` iff any comparability
precondition in Section 4.3 fails, or no dimension is comparable between
`R(X_c)` and `R_budget`.

> **`not_comparable` is not zero. It is not a value. It is a distinct
> outcome that the report must surface explicitly.**

---

## 6. The primary metric: Quantum_Resource_Exposure

### 6.1 Binary exposure per component

For each component `c` whose outcome is comparable:

```

Exposed(c, R_budget) = 1  if outcome(c, R_budget) = within_budget
Exposed(c, R_budget) = 0  if outcome(c, R_budget) = exceeds_budget
Exposed(c, R_budget) is undefined if outcome(c, R_budget) = not_comparable

```

`Exposed` is defined only where `outcome` is comparable.

### 6.2 Aggregate metric

Let:

- `N` = total number of components in the configuration.
- `N_comparable` = number of components with comparable outcome.
- `N_within` = number of components with `within_budget`.
- `N_exceeds` = number of components with `exceeds_budget`.
- `N_not_comparable` = number of components with `not_comparable`.

Define:

```

Quantum_Resource_Exposure(R_budget) =
N_within / N_comparable      if N_comparable > 0
not_evaluable                if N_comparable = 0

```

And separately:

```

Coverage(R_budget) = N_comparable / N     (defined for N > 0)

```

`Quantum_Resource_Exposure` and `Coverage` are **two distinct metrics**.
Neither substitutes for the other.

- `Quantum_Resource_Exposure` answers: *among components we can evaluate,
  what fraction is within budget?*
- `Coverage` answers: *what fraction of the configuration could be
  evaluated at all?*

When `N_comparable = 0`, the exposure value is the special token
`not_evaluable`, not `0.0`.

### 6.3 No zero-padding, no extrapolation

A component whose outcome is `not_comparable` is **never** counted as
within budget, **never** counted as exceeding budget, and **never**
treated as zero. It is excluded from the numerator of
`Quantum_Resource_Exposure` and from both the numerator and denominator
of `Coverage`.

---

## 7. Per-algorithm evaluation before family aggregation

> **All comparisons are performed at the level of the target algorithm
> and parameter set. Family-level aggregation follows, but never
> substitutes for algorithm-level evaluation.**

### 7.1 Algorithm-level outcomes

For each component `c`, `outcome(c, R_budget)` is determined by the
algorithm(s) that `c` uses, not by the family to which those algorithms
belong.

### 7.2 Family-level reporting (after algorithm-level evaluation)

After every component has been evaluated at the algorithm level, the
report may aggregate outcomes by family:

```

For each family f:
N_f            = |{ c : family(c) = f }|
N_f_comparable = |{ c : family(c) = f, outcome comparable }|
N_f_within     = |{ c : family(c) = f, outcome = within_budget }|

```

Family-level exposure:

```

QRE_f(R_budget) =
N_f_within / N_f_comparable      if N_f_comparable > 0
not_evaluable                    if N_f_comparable = 0

```

Family-level coverage:

```

Coverage_f(R_budget) = N_f_comparable / N_f      (defined for N_f > 0)

```

### 7.3 No family-level inference from a single algorithm estimate

A published estimate for one algorithm in a family does **not** permit
inference about other algorithms in the same family. If ML-KEM-768 has a
published estimate and ML-KEM-1024 does not, the comparison for
ML-KEM-1024 is `not_comparable`, not `within_budget` and not
`exceeds_budget`.

---

## 8. What the report contains

For each configuration, given a declared `R_budget`:

| Field | Meaning |
|---|---|
| `budget` | The declared `R_budget` vector |
| `assumptions` | The analyst's declared assumption set |
| `per_component` | For each `c`: outcome, algorithm, source, reason if not_comparable |
| `N` | Total components |
| `N_comparable` | Components with comparable outcome |
| `N_within` | Components within budget |
| `N_exceeds` | Components exceeding budget |
| `N_not_comparable` | Components not comparable |
| `exposure` | `N_within / N_comparable`, or `not_evaluable` |
| `coverage` | `N_comparable / N` |
| `per_family` | Same fields aggregated by family (Section 7.2) |
| `not_comparable_reasons` | Counts of failures by precondition (Section 4.3) |

The `not_comparable_reasons` field is mandatory. It records, for each
non-comparable component, which precondition failed (assumption set,
units, missing values, algorithm/parameter mismatch). Without it, the
report silently hides the reasons that a component could not be
evaluated.

---

## 9. Schema preview (V6-02 will implement)

A v0.6.0 configuration may include:

```json
"quantum_resources": {
  "ML-KEM-768": {
    "state": "estimate_available",
    "resource_vector": {
      "logical_qubits": 1234,
      "t_depth": 5678,
      "t_count": 91011
    },
    "source": "S01",
    "assumption_set": "surface-code, 1e-3 physical error, standard T-factory"
  },
  "ML-KEM-1024": {
    "state": "no_published_estimate",
    "note": "No published estimate found within search scope"
  },
  "HQC-128": {
    "state": "no_known_attack",
    "note": "No quantum attack on COD family found in reviewed literature"
  }
}
```

The schema and its validation rules are the subject of V6-02. This
document only previews the shape.

---

10. Validation preview (V6-02 will implement)

Indicative error codes (final set determined in V6-02):

Code Trigger
E50_QUANTUM_UNKNOWN_ALGORITHM quantum_resources entry references an algorithm not in the taxonomy
E51_QUANTUM_MISSING_SOURCE state = estimate_available but source missing
E52_QUANTUM_MALFORMED_VECTOR resource_vector missing a required dimension for its state
E53_QUANTUM_INCONSISTENT_STATE state = no_published_estimate but resource_vector present
E54_QUANTUM_INCOMPARABLE_ASSUMPTIONS Two records present but assumption sets differ in a way that makes comparison invalid

The exact set will be fixed in V6-02. No code is added in V6-01.

---

11. Non-claims

v0.6.0 does not claim:

1. No timeline. No prediction of when a quantum computer will be
   built.
2. No probability. No estimate of the likelihood of a quantum
   computer, of a quantum attack, or of a successful break.
3. No breakability claim. A component within_budget is not "broken";
   it is within a declared budget. A component exceeds_budget is not
   "safe"; it is outside a declared budget.
4. No safety claim from absence. not_comparable is not safety.
   no_published_estimate is not safety. no_known_attack is not safety.
5. No family inference. A published estimate for one algorithm does
   not extend to other algorithms in the same family.
6. No hardware model. The hardware assumptions in a source are part
   of its assumption_set; they are not endorsed as realistic.
7. No change to prior metrics. HHI, Impact, Exposure, ImplImpact,
   Impact_B+, Impact_min, Impact_max, and Impact_corr are
   unchanged.

---

12. Relationship to prior versions

v0.6.0 is additive:

· All v0.1.0–v0.5.0 metrics are unchanged.
· All v0.1.0–v0.5.0 tests pass unchanged.
· The quantum_resources field is optional. A configuration without it
  produces identical output to v0.5.0.
· Quantum_Resource_Exposure is a new metric that does not replace
  or subsume any prior metric.

The 476 tests of v0.5.0 remain valid. v0.6.0 adds tests; it does not
remove or weaken any.

---

13. Open questions (deferred)

The following are explicitly out of scope for v0.6.0:

· excess_ratio: a graded margin metric. Deferred to a later version.
· Aggregated exposure across families: how to weight families with
  different coverage. Deferred.
· Handling of estimates with wide error bars: the current model accepts
  a single point estimate per dimension. Deferred.
· Dynamic changes to R_budget over time. Deferred to v0.7.0+
  (Temporal Correlation).
· Hardware timeline modeling. Out of scope entirely.

---

14. Deliverables map

Phase Deliverable
V6-01 This specification + resource_model.md
V6-02 quantum_resources schema + validation codes E50–E54
V6-03 Quantum_Resource_Exposure and Coverage metrics
V6-04 Report.quantum_exposure + CLI flag --with-quantum-exposure
V6-05 V6-01 experiment (declare a budget, measure exposure and coverage)
V6-06 Paper, tag v0.6.0, GitHub release, Zenodo, PyPI

No code is written in V6-01. V6-02 begins only after the definitions in
this document are reviewed and approved.

---

15. Summary

v0.6.0 asks: can published quantum attack resource estimates reveal
exposure dimensions that structural diversity metrics cannot capture?

It answers with a binary, deterministic metric:

· A component is within_budget or exceeds_budget only if its
  estimate is comparable to the declared budget.
· If the estimate is not comparable, the outcome is not_comparable, and
  the component is excluded from the metric — not counted as zero.
· The metric Quantum_Resource_Exposure reports the fraction of
  comparable components that are within budget.
· Coverage reports the fraction of all components that could be
  evaluated at all.
· Family-level aggregation follows algorithm-level evaluation, never
  substitutes for it.

No timeline. No probability. No safety from absence. No family inference
from single-algorithm estimates. No change to any prior metric.

The metric is a question about declared budgets and published estimates,
answered deterministically. It is computed, not predicted.

---

## 16. Terminology note

The field name `exposure` in the report may be misleading. It does **not**
mean "exposure = 1.0 is dangerous". The three values mean:

- **`exposure = 1.0`**: all comparable components have resource estimates
  that are **within** the declared budget. The budget is large enough to
  cover the attack, **according to the model and assumptions recorded**.
  It does not mean the system is safe, and it does not mean an attack has
  succeeded.
- **`exposure = 0.0`**: all comparable components have resource estimates
  that **exceed** the declared budget. It does not mean the system is safe.
- **`exposure = not_evaluable`**: the metric could not be computed at all
  (no budget, no estimates, or no comparable dimensions).

The name `exposure` is retained in code for backward compatibility. The
report surfaces `coverage` separately so that a reader can distinguish a
result computed over full coverage from one computed over partial coverage.

---

## 17. Comparability precondition (restated for B and C scenarios)

In the V6-01 experiment (scenarios B and C), the budget has three
dimensions (`logical_qubits`, `t_depth`, `t_count`). The estimate
(`qr_valid.json`) has the same three dimensions. Both must be present in
the estimate and in the budget for the comparison to be meaningful.

The mere presence of numbers is not sufficient. The assumption sets must
also match. This is why `_compare_vector` in `metrics.py` compares only
dimensions that are present in both vectors, and why the spec records
this constraint in Section 4.3.
