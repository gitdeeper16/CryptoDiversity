# CryptoDiversity v0.6.0 — Quantum Resource Exposure

**Samir Baladi**
Ronin Institute for Independent Scholarship / Rite of Renaissance

**Version:** 0.6.0
**Date:** 2026-12-12
**DOI:** 10.5281/zenodo.25114780
**Builds on:** v0.5.0 (10.5281/zenodo.25087474)

---

## Abstract

CryptoDiversity v0.1.0–v0.5.0 measure **structural diversity**: family
composition, implementation distribution, declared correlation, and
overlap in shared failure units. None of these metrics asks:

> *How exposed is a configuration to a quantum attack whose resource
> requirements are estimated in the published literature?*

v0.6.0 asks this question with the same determinism that governs every
prior version: no probabilities, no timelines, no claims about hardware.
Only declared budgets and published estimates.

The metric `Quantum_Resource_Exposure` reports the fraction of
**comparable** components whose attack resource estimates are **within**
a declared budget. A separate metric `Coverage` reports the fraction of
all components that could be evaluated at all. A third outcome,
`not_comparable`, is explicit: it is **not** zero, and it does not mean
"safety".

The V6-01 experiment (four scenarios) shows three distinct outcomes:

| Scenario | exposure | coverage |
|---|---|---|
| A: no budget | `not_evaluable` | 0.0 |
| B: tiny budget | 0.0 | 1.0 |
| C: huge budget | 1.0 | 1.0 |
| D: no estimates | `not_evaluable` | 0.0 |

The distinction between "0.0" and "not_evaluable" is maintained
explicitly. The metric does not convert absence of evidence into a zero
value. It does not convert published estimates into claims of actual
breakability.

---

## 1. Motivation

v0.5.0 completed a sequence on structural diversity. The framework now
measures four dimensions of risk concentration: family composition
(Type A), implementation distribution (Type B), correlation (v0.4.0),
and overlap (v0.5.0). None of these asks about **quantum exposure**.

The missing question is:

> *Given a published estimate of the quantum resources required to
> attack algorithm X, and a declared budget of attack resources, is a
> component using X within that budget?*

The question is deterministic. The budget is declared by the analyst,
not inferred by the tool. The estimates come from the published
literature, not from the tool. The comparison is a vector inequality,
not a probability.

---

## 2. Research question

> **Can quantum attack resource estimates reveal cryptographic exposure
> dimensions that structural diversity metrics cannot capture?**

The question is not "when will X be broken". It is: "given a published
resource estimate and a declared attack budget, does a configuration
have components whose algorithms are within that budget?"

---

## 3. Key distinctions

v0.6.0 distinguishes three concepts that are often conflated:

| Concept | Computable? | In scope? |
|---|---|---|
| Resource estimate | ✅ from literature | ✅ |
| Resource requirement | ✅ under stated assumptions | ✅ |
| Quantum availability horizon | ❌ requires hardware model | ❌ |
| Probability of a quantum computer | ❌ | ❌ |

The **availability horizon** — the year when a quantum computer of a
given size will exist — is out of scope. It would require a hardware
model that v0.6.0 does not have.

---

## 4. Resource model

### 4.1 Resource vector

A **resource vector** `R(X)` for an algorithm `X` is a tuple:

```

R(X) = (logical_qubits?, t_depth?, t_count?, max_qubits_per_gate?)

```

Each dimension is optional. The vector is accompanied by:

- `assumption_set`: the assumptions under which the estimate was derived.
- `source`: the identifier of the source in `resource_model.md`.

### 4.2 Attack budget

The analyst declares a **budget vector** `R_budget`:

```

R_budget = (Q_max, D_max, T_max, ...)

```

The budget is declared. It is not inferred.

### 4.3 Comparability precondition

A comparison is permitted only if:

1. **Same relevant assumption set.** The `assumption_set` of the
   estimate and the analyst's declared assumptions agree in the
   dimensions that matter.
2. **Same units and definitions.** `logical_qubits` means the same
   thing in both.
3. **Values available in both.** For every dimension `d` present in
   both vectors, both must provide a numeric value.
4. **Same algorithm and parameter level.** ML-KEM-768 is compared to
   ML-KEM-768, not to ML-KEM-1024.

If any of these conditions fails, the result is `not_comparable`. No
substitution, no zero-padding, no extrapolation.

### 4.4 Vector comparison

The comparison `R(X) ≼ R_budget` holds if and only if, for every
dimension `d` present in both vectors:

```

R(X)[d] ≤ R_budget[d]

```

Dimensions present in only one vector are not compared. They are not
treated as zero.

### 4.5 Partial-dimension comparison

When the budget contains fewer dimensions than the estimate:

- Only the dimensions present in both are compared.
- Dimensions present in the estimate but absent from the budget are
  not compared.
- The result is based only on the common dimensions.

A component can be `exceeds_budget` on `logical_qubits` alone, even if
`t_depth` and `t_count` are not constrained by the budget. The report
surfaces this explicitly through the `reason` field.

---

## 5. The metric

### 5.1 Three-valued outcome

For each component `c`:

```

outcome(c, R_budget) ∈ {within_budget, exceeds_budget, not_comparable}

```

### 5.2 Quantum_Resource_Exposure

```

Quantum_Resource_Exposure(R_budget) =
N_within / N_comparable      if N_comparable > 0
not_evaluable                if N_comparable = 0

```

### 5.3 Coverage

```

Coverage(R_budget) = N_comparable / N     (defined for N > 0)

```

`Quantum_Resource_Exposure` and `Coverage` are two distinct metrics.
Neither substitutes for the other.

### 5.4 Terminology

The field name `exposure` may be misleading. The three values mean:

- **`exposure = 1.0`**: all comparable components have estimates
  **within** the declared budget. It does not mean the system is safe.
- **`exposure = 0.0`**: all comparable components have estimates
  **exceeding** the declared budget. It does not mean the system is
  unsafe.
- **`exposure = not_evaluable`**: the metric could not be computed
  (no budget, no estimates, or no comparable dimensions).

The name is retained for backward compatibility.

---

## 6. Per-algorithm evaluation before family aggregation

All comparisons are performed at the level of the target algorithm and
parameter set. Family-level aggregation follows, but never substitutes
for algorithm-level evaluation.

A published estimate for ML-KEM-768 does not permit inference about
ML-KEM-1024. If ML-KEM-1024 has no published estimate, its comparison
is `not_comparable`.

---

## 7. V6-01 experiment

### 7.1 Design

Four scenarios:

- **A**: `qr_valid.json` (with estimate), no `quantum_budget`.
- **B**: `qr_valid.json`, tiny budget `{logical_qubits: 100}`.
- **C**: `qr_valid.json`, huge budget `{logical_qubits: 2000, t_depth: 10000, t_count: 100000}`.
- **D**: `qr_no_field.json` (no estimates), budget `{logical_qubits: 10000}`.

### 7.2 Observed results

| Scenario | budget | exposure | coverage | outcome | reason |
|---|---|---|---|---|---|
| A | (none) | `not_evaluable` | 0.0 | not_comparable | "no budget declared" |
| B | 100 qubits | 0.0 | 1.0 | exceeds_budget | "logical_qubits: 1234 > 100" |
| C | 3 dims | 1.0 | 1.0 | within_budget | None |
| D | 10000 qubits | `not_evaluable` | 0.0 | not_comparable | "no quantum_resources entry for 'ML-KEM'" |

### 7.3 What the experiment demonstrates

- `not_evaluable` is not `0.0` (A and D).
- `Coverage` separates coverage from exposure.
- `reason` explains why a component is `not_comparable`.
- `reason` records which dimension exceeded the budget for
  `exceeds_budget`.
- A component with a tiny budget is `exceeds_budget` even if only
  one dimension is constrained.

---

## 8. Non-claims

v0.6.0 does **not** claim:

1. **No timeline.** No prediction of when a quantum computer will be
   built.
2. **No probability.** No estimate of the likelihood of a quantum
   computer, of a quantum attack, or of a successful break.
3. **No breakability claim.** A component `within_budget` is not
   "broken". A component `exceeds_budget` is not "safe".
4. **No safety from absence.** `not_comparable` is not safety.
   `no_published_estimate` is not safety. `no_known_attack` is not
   safety.
5. **No family inference.** A published estimate for one algorithm
   does not extend to other algorithms in the same family.
6. **No hardware model.** The hardware assumptions in a source are
   part of its `assumption_set`. They are not endorsed as realistic.
7. **No change to prior metrics.** HHI, Impact, Exposure, ImplImpact,
   `Impact_B+`, `Impact_min`, `Impact_max`, and `Impact_corr` are
   unchanged.

---

## 9. Relationship to prior versions

v0.6.0 is **additive**:

- All v0.1.0–v0.5.0 metrics are unchanged.
- All v0.1.0–v0.5.0 tests pass unchanged.
- The `quantum_resources` and `quantum_budget` fields are optional. A
  configuration without them produces identical output to v0.5.0.
- `Quantum_Resource_Exposure` is a new metric. It does not replace or
  subsume any prior metric.

The 523 tests of v0.5.0 remain valid. v0.6.0 adds tests; it does not
remove or weaken any.

---

## 10. Implementation

| Component | Change |
|---|---|
| `config.py` | `ResourceEntry`, `Configuration.quantum_resources`, `Configuration.quantum_budget` |
| `validate.py` | `_validate_quantum_resources` with E50–E53 |
| `metrics.py` | `compute_quantum_exposure` |
| `report.py` | `QuantumExposure`, `QuantumExposureComponent`, `Report.quantum_exposure`, `analyze(with_quantum_exposure=...)` |
| `cli.py` | `--with-quantum-exposure` |

Tests: 523 passing (v0.5.0 had 476). Coverage: 90%.

---

## 11. Open questions

Deferred to later versions:

- `excess_ratio`: a graded margin metric.
- Aggregated exposure across families: how to weight families with
  different coverage.
- Wide error bars: the current model accepts a single point estimate
  per dimension.
- Dynamic changes to `R_budget` over time (v0.7.0+).
- Hardware timeline modeling (out of scope entirely).

---

## 12. Summary

v0.6.0 asks: can published quantum attack resource estimates reveal
exposure dimensions that structural diversity metrics cannot capture?

It answers with a **binary, deterministic metric** over **comparable**
components:

- A component is `within_budget` or `exceeds_budget` only if its
  estimate is comparable to the declared budget.
- If the estimate is not comparable, the outcome is `not_comparable`,
  and the component is excluded from the metric — not counted as zero.
- `Quantum_Resource_Exposure` reports the fraction of comparable
  components within budget.
- `Coverage` reports the fraction of all components that could be
  evaluated at all.
- `reason` records, for each non-comparable component, why it could not
  be compared.

No timeline. No probability. No safety from absence. No family
inference from single-algorithm estimates. No change to any prior
metric.

The metric is a question about declared budgets and published
estimates, answered deterministically. It is computed, not predicted.

---

## References

- Herfindahl, O. C. (1950). *Concentration in the steel industry.*
- Shor, P. W. (1997). Polynomial-time algorithms for prime factorization
  and discrete logarithms on a quantum computer. *SIAM J. Comput.*, 26(5),
  1484–1509.
- Gidney, C., & Ekerå, M. (2021). How to factor 2048 bit RSA integers in
  8 hours using 20 million noisy qubits. *Quantum*, 5, 433.
- Häner, T., Roetteler, M., & Svore, K. M. (2020). Factoring using 2n+2
  qubits with Toffoli based modular multiplication.
- Mosca, M. (2018). Cybersecurity in an era with quantum computers: Will
  we be ready? *IEEE Security & Privacy*, 16(5), 38–41.
- Bernstein, D. J., & Lange, T. (2017). Post-quantum cryptography.
  *Nature*, 549(7671), 188–194.
- NIST IR 8547 (2024). Transition to Post-Quantum Cryptography Standards.
- Baladi, S. (2026). CryptoDiversity v0.5.0: Overlapping Dependency
  Correlation. Zenodo. https://doi.org/10.5281/zenodo.25087474
