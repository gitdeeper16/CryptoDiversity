# CryptoDiversity — Taxonomy, Configuration Model, Metric Model

Version: v0.1.0-draft
Status: DRAFT — six modifications applied. Pending manual verification
        of C6, C9, C10, then freeze as v0.1.0.
Purpose: Fix families, algorithms, configuration model, and metric
         definitions for the CryptoDiversity experiment.

Sources: NIST FIPS, NIST announcements, ETSI, IETF drafts.

---

## 1. TAXONOMY — Algorithm Families

### 1.1 Two-level classification

A "family" means a mathematical assumption family. Within a broad
family, "assumption subtypes" further distinguish algorithms.

| Broad family | Assumption subtype | Example algorithms      |
|--------------|--------------------|-------------------------|
| LAT          | Module-LWE         | ML-KEM, ML-DSA          |
| LAT          | NTRU lattice       | FN-DSA                  |
| COD          | Quasi-cyclic codes | HQC                     |
| COD          | Goppa codes        | Classic McEliece        |
| HASH         | Stateless hash     | SLH-DSA                 |

### 1.2 Operational algorithms (with sources)

| Algorithm          | Broad family | Subtype           | Status                                                        | Source |
|--------------------|--------------|-------------------|---------------------------------------------------------------|--------|
| ML-KEM             | LAT          | Module-LWE        | Standard (FIPS 203, Aug 2024)                                 | NIST FIPS 203 |
| ML-DSA             | LAT          | Module-LWE        | Standard (FIPS 204, Aug 2024)                                 | NIST FIPS 204 |
| FN-DSA             | LAT          | NTRU lattice      | Selected for standardization; FIPS 206 in development         | NIST FN-DSA project page |
|                    |              |                   | (Historically "Falcon". Canonical identifier in this project: FN-DSA.) |
| HQC                | COD          | Quasi-cyclic      | Selected for standardization (announced 2025-03-11)           | NIST news release, 2025-03-11 |
| Classic McEliece   | COD          | Goppa             | NIST PQC 4th round; not selected for standardization          | NIST PQC round 4 |
| SLH-DSA            | HASH         | Stateless hash    | Standard (FIPS 205, Aug 2024)                                 | NIST FIPS 205 |

### 1.3 Function binding (required for substitute validation)

Each operational algorithm declares which cryptographic function(s)
it serves. A requirement may only list algorithms (primary or
substitute) that serve the requirement's function.

| Algorithm          | Supported function |
|--------------------|--------------------|
| ML-KEM             | kem                |
| HQC                | kem                |
| ML-DSA             | sig                |
| FN-DSA             | sig                |
| SLH-DSA            | sig                |

**Rule**: A requirement with `function = "kem"` may only list ML-KEM
or HQC (primary or substitute). A requirement with `function = "sig"`
may only list ML-DSA, FN-DSA, or SLH-DSA. Any other combination is
a validation error.

This rule is enforced by the tool (`ALGORITHM_FUNCTION_MISMATCH`).
It is defined here because the taxonomy is the single source of
truth for family, algorithm, and function.

### 1.4 Historical / broken algorithms (EXCLUDED)

| Algorithm | Broad family | Status                         | Source |
|-----------|--------------|--------------------------------|--------|
| SIKE      | Isogeny      | Broken (Castryck-Decru, 2022)  | ePrint 2022/975 |
| Rainbow   | Multivariate | Broken (Beullens, 2022)        | ePrint 2022/214 |

### 1.5 Family failure — what it means

A "family failure" is a **modeled analytical scenario** in which all
algorithms assigned to the selected broad family are treated as
unavailable. This is a stress-test assumption for risk analysis,
NOT a claim that a single cryptanalytic breakthrough would
necessarily compromise every algorithm in that family.

---

## 2. CONFIGURATION MODEL

### 2.1 Component schema

```json
{
  "id": "svc_a",
  "primary_requirement": "kem",
  "primary_family": "LAT",
  "primary_family_rationale": "KEM is the designated concentration anchor",
  "requirements": [
    {
      "function": "kem",
      "primary": ["ML-KEM"],
      "substitutes": []
    }
  ],
  "implementation": "build-a"
}
```

· primary_requirement — names WHICH requirement anchors the
  primary family.
· primary_family — broad family for HHI. Declared, not inferred.
· primary_family_rationale — one-sentence justification.
· substitutes — fallbacks for the same function. Cross-family
  substitutes count for Impact but not for HHI.
· implementation — library/build identifier for Type B.

2.2 Dependency types

· Type A (mathematical): shared broad family.
· Type B (implementation): shared library, build, or artifact.
  Split into ImplExposure (structural) and ImplImpact
  (analytical, requires scope).
· Type C (operational): out of scope for v0.1.

---

3. METRIC MODEL

3.1 Primary-Family Concentration (HHI)

```
p_f = (number of components with primary_family = f) / N
HHI = Σ_f p_f²
```

Range: [1/k, 1.0].

What it measures: concentration of declared primary-family
assignments.

What it does NOT measure:

· Substitutes.
· All mathematical dependencies within components.
· Implementation sharing.

3.2 Family Failure Impact (Impact)

```
incapable(c, f) := true  iff
    ∃ r ∈ requirements(c) :
        ∀ a ∈ (primary(r) ∪ substitutes(r)) :
            broad_family(a) = f

Impact(f) = (number of c with incapable(c, f) = true) / N
```

Range: [0, 1]. Interpretation: fraction of components that lose
their required cryptographic capability if all algorithms in
family f are unavailable.

3.3 ImplExposure vs ImplImpact

· ImplExposure(impl) = (number of components depending on impl) / N
  — structural, no failure scope needed.
· ImplImpact(impl, scope) = (number of components losing required
    capability under failure of impl at scope) / N — requires an
  explicit scope (whole library / one algorithm module / one build
  artifact).

3.4 Shannon entropy (secondary only)

H = -Σ_f p_f · log₂(p_f)

3.5 Ground truth — computed manually, not embedded

Values in Section 4 are test assertions, not results.

---

4. CONFIGURATIONS C1–C10

C1 — Single LAT KEM

1 component, LAT, {kem: [ML-KEM]}

· HHI = 1.0, Impact(LAT) = 1.0

C2 — Single LAT SIG

1 component, LAT, {sig: [ML-DSA]}

· HHI = 1.0, Impact(LAT) = 1.0

C3 — Single COD KEM

1 component, COD, {kem: [HQC]}

· HHI = 1.0, Impact(COD) = 1.0

C4 — Single component, two LAT algorithms

1 component, LAT, {kem: [ML-KEM]}, {sig: [ML-DSA]}

· HHI = 1.0, Impact(LAT) = 1.0
· Purpose: count ≠ diversity.

C5 — Single component, ML-KEM + FN-DSA

1 component, LAT, {kem: [ML-KEM]}, {sig: [FN-DSA]}

· HHI = 1.0, Impact(LAT) = 1.0

C6 — 3 components, LAT + COD with one substitute

· A: LAT, {kem: [ML-KEM]}, build-a
· B: COD, {kem: [HQC]}, build-b
· C: LAT, {kem: primary [ML-KEM], subs [HQC]}, build-c
· HHI = 5/9 ≈ 0.556
· Impact(LAT) = 1/3 ≈ 0.333, Impact(COD) = 1/3 ≈ 0.333
· Purpose: HHI > Impact. Independence of metrics.

C7 — 3 components, LAT + HASH with one substitute

· A: LAT, {sig: [ML-DSA]}, build-a
· B: HASH, {sig: [SLH-DSA]}, build-b
· C: LAT, {sig: primary [ML-DSA], subs [SLH-DSA]}, build-c
· HHI = 0.556, Impact(LAT) = 1/3, Impact(HASH) = 1/3

C8 — 3 components, LAT + COD + HASH, no substitutes

· A: LAT, {kem: [ML-KEM]}, build-a
· B: COD, {kem: [HQC]}, build-b
· C: HASH, {sig: [SLH-DSA]}, build-c
· HHI = 1/3 ≈ 0.333
· Impact(LAT) = Impact(COD) = Impact(HASH) = 1/3

C9 — Same family structure as C8, shared build

All components use impl = liboqs-0.12.0-shared-build.

· Type A: HHI = 1/3, Impact = 1/3 each family.
· ImplExposure("liboqs-0.12.0-shared-build") = 1.0.
· ImplImpact at wrapper/build scope = 1.0.

C10 — Same family structure as C8, independent builds

· A impl = liboqs-0.12.0-build-a
· B impl = liboqs-0.12.0-build-b
· C impl = liboqs-0.12.0-build-c
· The build identifiers are SYNTHETIC — they represent
  hypothetical independent build artifacts from the same source
  tree. They are a counterfactual to C9, not a claim about any
  real deployment.
· Type A: HHI = 1/3, Impact = 1/3 each.
· ImplExposure per build = 1/3.
· ImplImpact per build at wrapper scope = 1/3.

---

5. C9 vs C10

Metric C9 C10
HHI 0.333 0.333
Impact per family 0.333 0.333
ImplExposure 1.0 0.333 each
ImplImpact (wrapper scope) 1.0 0.333 each

Type A identical, Type B diverges. Confirms independent axes.

---

6. NOT IN SCOPE

· Tool API, output format, sensitivity analysis.
· Real institutional data.
· Type C (operational).
· Subtype-level failure.

---

7. STATUS

DRAFT v0.1.0-draft. Pending manual verification of C6, C9, C10
(Section 9). To freeze as v0.1.0 after review.

---

8. SIX MODIFICATIONS APPLIED

1. HHI renamed to Primary-Family Concentration.
2. primary_requirement + primary_family_rationale added.
3. Family failure defined as modeled scenario; two-level taxonomy.
4. Type B split into ImplExposure / ImplImpact.
5. C9/C10 documented; C10 identifiers flagged synthetic.
6. Per-algorithm sources replace generic NIST IR 8105.

---

9. MANUAL VERIFICATION

C6

· p_LAT = 2/3, p_COD = 1/3 → HHI = 4/9 + 1/9 = 5/9 ≈ 0.556 ✓
· Impact(LAT): A incapable → 1/3 ✓
· Impact(COD): B incapable → 1/3 ✓
· HHI ≠ Impact ✓

C9

· Type A: HHI = 1/3, Impact = 1/3 each ✓
· ImplExposure = 1.0 ✓
· ImplImpact(wrapper scope) = 1.0 ✓

C10

· Type A: identical to C9 ✓
· ImplExposure per build = 1/3 ✓
· ImplImpact per build = 1/3 ✓
