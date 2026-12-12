# CryptoDiversity v0.6.0 — Resource Model and Evidence Catalog

**Version:** 0.6.0-draft
**Status:** V6-01 deliverable
**Date:** 2026-12-12
**Builds on:** v0.5.0 (DOI 10.5281/zenodo.25087474)

---

## 0. Governing principle

> **The absence of evidence is not a zero value. Published estimates are
> not claims of actual breakability. This document records only what is
> supported by the cited literature, and labels explicitly what is not.**

This principle governs every field, every record, and every comparison in
v0.6.0. It is stated here so that no later metric, schema, or report can
silently violate it.

---

## 1. Purpose

Before defining any metric (`Quantum_Resource_Exposure`), CryptoDiversity
must answer three questions precisely:

1. **What is a resource vector?** Which dimensions do we accept, and in
   which units?
2. **What counts as evidence?** Which sources are accepted, and under which
   assumptions?
3. **How do we represent absence?** How do we distinguish "no published
   estimate", "no known attack", and "unknown"?

This document answers those three questions. It does **not** define a
metric. It defines the inputs a metric may later consume.

---

## 2. Resource vector

A **resource vector** `R(X)` for an algorithm `X` is a tuple of dimensions.
Not all dimensions are required. Each record declares which dimensions it
provides, and in which units.

### 2.1 Accepted dimensions

| Dimension | Unit | Required? | Meaning |
|---|---|---|---|
| `logical_qubits` | count | optional | Number of logical qubits required by the attack |
| `t_depth` | count | optional | Sequential depth of T gates (time complexity proxy) |
| `t_count` | count | optional | Total number of T gates |
| `max_qubits_per_gate` | count | optional, conditional | Maximum qubits participating in a single gate (architecture constraint) |

### 2.2 Notes on each dimension

- **`logical_qubits`**: the number of error-corrected qubits the algorithm
  requires. It is **not** the number of physical qubits; the mapping from
  logical to physical depends on the error-correction scheme, which is an
  assumption of the source.
- **`t_depth`**: the sequential depth of T gates. It is a proxy for time
  under a given clock rate. It is **not** wall-clock time.
- **`t_count`**: total T gates. It is a proxy for total work. It is **not**
  energy, cost, or wall-clock time.
- **`max_qubits_per_gate`**: **not** a general measure of attack resources
  in the same sense as the other three. It is an architectural constraint
  that may or may not be published. It is recorded **when available** and
  **must not be assumed** for every estimate.

### 2.3 Comparability constraint

> **Two estimates are comparable only if they share the same assumption
> set.** Assumption sets include, but are not limited to:
>
> - error-correction scheme (surface code, color code, ...),
> - physical error rate,
> - magic-state factory design,
> - routing / architecture model,
> - T-gate synthesis method,
> - classical post-processing assumptions.

If two estimates differ in assumption set, they **may be reported side by
side** but **must not be combined** into a single comparison, average, or
aggregate. The `assumption_set` field is mandatory for every record.

---

## 3. Evidence catalog

The catalog is the list of accepted sources. It is not closed: it can be
extended in later versions, but every addition must satisfy the rules in
Section 4.

### 3.1 Accepted sources (initial catalog)

| ID | Source | Year | Target | Vector provided | Assumption set |
|---|---|---|---|---|---|
| `S01` | Gidney & Ekerå | 2021 | RSA-2048 | `logical_qubits`, `t_depth`, `t_count` | surface code, magic-state factories, 20M physical qubits |
| `S02` | Häner, Roetteler, Svore | 2020 | ECC-256 | `logical_qubits`, `t_depth` | similar surface-code assumptions |

**This catalog is provisional.** v0.6.0 does not claim to cover all
published estimates. It claims to record what has been verified under the
rules below. Additional sources may be added in later versions, provided
they satisfy Section 4.

### 3.2 What the catalog does NOT contain

- **No PQC attack estimates.** At the time of writing, no peer-reviewed
  resource estimate for a quantum attack on ML-KEM, ML-DSA, FN-DSA, HQC,
  Classic McEliece, or SLH-DSA has been cataloged. This is a factual
  statement about the state of the literature we reviewed, not a claim
  that no such attack exists.
- **No hardware timeline.** The catalog records attack resources, not
  when such resources might become available.
- **No non-peer-reviewed sources.** Blog posts, preprints without review,
  and vendor claims are excluded unless explicitly labeled as such and
  flagged in the `assumption_set`.

---

## 4. Rules for accepting a source

A source is accepted if and only if:

1. It is **peer-reviewed** or **widely cited** and clearly identifiable.
2. It provides **at least one** resource vector dimension.
3. It specifies an **assumption set** (error-correction, physical error
   rate, architecture).
4. It **does not** make claims about hardware timelines as part of the
   estimate (timeline claims, if present, are separated from the estimate
   and not used).

Sources that do not meet these rules are not cataloged. The absence of a
source in the catalog is not evidence that no such source exists.

---

## 5. Data states

Every algorithm `X` in a v0.6.0 configuration has exactly one **data
state**:

| State | Meaning |
|---|---|
| `estimate_available` | A published resource estimate exists and is cataloged |
| `no_published_estimate` | No published resource estimate was found within the search scope defined in Section 6 |
| `no_known_attack` | No quantum attack is known within the literature reviewed |
| `unknown` | Available information is insufficient to classify |

### 5.1 Critical distinction

- **`no_published_estimate`** ≠ **`no_known_attack`**. The first says "we did
  not find an estimate", the second says "we did not find an attack".
  These are different claims.
- **`no_known_attack`** ≠ **`safe`**. It says "no attack is known to us".
  It does not say "no attack exists".
- **`unknown`** ≠ **`estimate_available`**. It says "we could not classify
  this case", not "we have an estimate".

### 5.2 Example (ML-KEM)

At the time of writing, the catalog contains no published resource
estimate for a quantum attack on ML-KEM. This fact is recorded as:

```json
"ML-KEM": {
  "state": "no_published_estimate",
  "note": "No published resource estimate found within the search scope of Section 6"
}
```

This is not the same as no_known_attack. It is not the same as
safe. It is also not unknown, because we can classify the case
precisely: we looked, and we did not find an estimate.

5.3 Example (COD family)

At the time of writing, the catalog contains no published quantum attack
on code-based PQC (HQC, Classic McEliece) within the reviewed literature.
This is recorded as:

```json
"COD": {
  "state": "no_known_attack",
  "note": "No quantum attack on COD family found in reviewed literature"
}
```

This is not a claim of safety. It is a claim about the state of the
reviewed literature.

---

6. Search scope

The search scope for the initial catalog is:

· peer-reviewed papers in IACR, IEEE, ACM, and NIST publications,
· surveys that cite primary estimates,
· NIST IR 8547 and related transition documents.

The scope is documented so that no_published_estimate is meaningful: it
means "no estimate found within this scope". It does not mean "no
estimate exists in any source anywhere".

---

7. What this document does NOT do

· It does not define Quantum_Resource_Exposure. That is the job of
  quantum_horizon_spec.md.
· It does not define the schema for quantum_resources in the
  Configuration object. That is V6-02.
· It does not define validation codes. That is V6-02.
· It does not modify any v0.1.0–v0.5.0 behavior. The core engine and
  all 476 tests remain unchanged.

---

8. Comparison rule (forward reference)

A later document (quantum_horizon_spec.md) will define the comparison
between a resource vector R(X) and a budget vector R_budget. That
comparison will be subject to the following constraints, established here:

1. All available dimensions must be within the budget. It is not
   sufficient for logical_qubits to be within budget if t_depth is not.
2. Only comparable estimates may be compared. Estimates with different
   assumption sets are reported side by side, not compared.
3. Absent dimensions are not zero. If a dimension is not provided by
   the source, it is not treated as within budget by default.

The precise inequality will be defined in quantum_horizon_spec.md.

---

9. Summary

v0.6.0 requires a careful separation between:

· what is published (resource estimates),
· what is assumed (assumption sets),
· what is unknown (absence of evidence, absence of attack,
  insufficient information).

This document establishes the vocabulary, the catalog, and the rules for
future comparisons. It does not yet define a metric. It defines the ground
on which a metric can be built without misrepresenting what we know.
