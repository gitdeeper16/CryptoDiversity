# Cryptographic Assumption Concentration: Beyond Algorithm Counting

**Version**: v0.1.0-draft
**Status**: Draft (pre-review, comments welcome)
**Authors**: Samir Baladi
**Affiliation**: Ronin Institute / Rite of Renaissance
**ORCID**: 0009-0003-8903-0029

---

## Abstract

Organizations migrating to post-quantum cryptography often count
deployed algorithms as a proxy for cryptographic diversity. This
paper shows that this proxy is insufficient. We introduce
CryptoDiversity, a framework for measuring two independent axes of
dependency: **Type A** (mathematical assumption family) and
**Type B** (software implementation). We define two metrics per
axis: Primary-Family Concentration (HHI) and Family Failure Impact
for Type A; Implementation Exposure and Implementation Failure
Impact for Type B. We report three experiments on synthetic
configurations.

**D-001** establishes the baseline: HHI and Impact can coincide
(symmetric configurations) or diverge (configurations with
functional substitutes). **D-002** shows that HHI can remain
constant while Impact changes when a substitute from a different
family is added; adding multiple substitutes from the same family
does not change Impact. **D-003** shows that Type B distribution
is independent of Type A: configurations with identical HHI can
have implementation exposure ranging from 1/3 per build to 1.0 in
a single shared build.

**Limits.** All experiments use synthetic configurations. In
v0.1.0, Exposure and Impact are numerically equal for Type B by
modeling assumption (no alternative implementation paths). The
paper does not claim absolute security measurement, nor
mathematical independence between algorithm families. It shows
that counting algorithms or measuring only family concentration
misses two structural dimensions of risk concentration.

**Keywords**: post-quantum cryptography, cryptographic
diversity, risk concentration, HHI, implementation dependency.

---

## 1. Introduction

The migration to post-quantum cryptography (PQC) is often framed as
a problem of selecting algorithms: choose ML-KEM, ML-DSA, and
perhaps a fallback, and you are "diverse". This framing is
incomplete.

Two configurations can both deploy three PQC algorithms and yet
differ substantially in their structural risk. One may have all
three algorithms rooted in the same mathematical family; another
may span three families. One may have all three delivered by a
single software build; another may have three independent builds.
Counting algorithms does not distinguish these cases.

This paper introduces **CryptoDiversity**, a framework that
measures two independent axes:

- **Type A**: mathematical assumption dependency. Which families
  do the algorithms belong to?
- **Type B**: implementation dependency. Which software builds do
  the components depend on?

For Type A we define two metrics:
- **Primary-Family Concentration (HHI)**: the concentration of
  declared primary-family assignments across components.
- **Family Failure Impact**: the fraction of components that lose
  required capability if a family fails, accounting for
  functional substitutes.

For Type B we define:
- **Implementation Exposure**: the fraction of components that
  depend on a given implementation.
- **Implementation Failure Impact**: the fraction of components
  that lose required capability if a given implementation fails.

We report three experiments on synthetic configurations. The
central findings:

1. HHI (family concentration) does not capture functional
   resilience. A configuration with moderate HHI can have
   substantially lower Impact when a substitute from a different
   family exists (D-002).

2. Adding more algorithms from the same family does not reduce
   Impact. What matters is the **presence** of at least one
   substitute from a different family, not the **number** of
   substitutes (D-002).

3. HHI does not capture implementation concentration. A
   configuration with low HHI can have maximal implementation
   concentration (all components on one build), or minimal
   (three independent builds) — with the same Type A metrics
   (D-003).

**Contributions.**
- A two-axis framework for measuring cryptographic dependency.
- A tool (cryptodiversity 0.1.0) with 128 tests.
- Three experiments (D-001, D-002, D-003) on synthetic
  configurations, with frozen records.
- A clear demonstration that algorithm counting is not enough.

**What this paper does NOT claim.**
- That real-world institutional data has been analyzed.
- That HHI is "wrong" in any absolute sense.
- That the three families (LAT, COD, HASH) are independent in
  all mathematical senses (only that they are conventionally
  distinct).
- That Exposure and Impact are numerically independent in
  v0.1.0 (they are equal by construction).
- That any specific configuration is "more secure".

---

## 2. Background and Motivation

### 2.1 PQC migration

NIST standardized ML-KEM (FIPS 203), ML-DSA (FIPS 204), and
SLH-DSA (FIPS 205) in 2024. HQC was selected for standardization
in 2025 as a code-based fallback. The migration to PQC is expected
to take years; organizations deploying PQC today will run it for
decades.

### 2.2 Algorithm diversity and risk concentration

Diversity in deployed cryptographic algorithms is often assumed to
reduce risk. A single algorithmic break should affect fewer
systems if the algorithms belong to different families.

However, "diversity" is not well-defined. Three notions are often
conflated:

- **Count diversity**: number of distinct algorithms deployed.
- **Family diversity**: number of distinct mathematical families
  (lattices, codes, hashes, ...).
- **Implementation diversity**: number of distinct software
  implementations deployed.

These are independent notions. This paper formalizes two of them
(Type A and Type B) and shows that they are independent axes,
each requiring its own measurement.

### 2.3 Prior work

Prior work on cryptographic migration (e.g., migration checklists
under NIST and ETSI) typically focuses on **what to migrate**, not
**how concentrated the resulting structure is**. This paper
focuses on the latter.

### 2.4 What this paper adds

Two metrics per axis, applied to synthetic configurations, with
three experiments. The contribution is methodological: a way to
measure what algorithm counting misses.

---

## 3. The CryptoDiversity Framework

### 3.1 Mathematical assumption taxonomy

We classify algorithms into broad families based on their
mathematical assumption:

| Family | Example algorithms | Assumption | Example subtypes |
|--------|---------------------|------------|------------------|
| LAT    | ML-KEM, ML-DSA, FN-DSA | Lattice problems | Module-LWE, NTRU |
| COD    | HQC, Classic McEliece | Code decoding | Quasi-cyclic, Goppa |
| HASH   | SLH-DSA | Hash function security | XMSS/LMS hierarchy |

Each family contains subtypes (Module-LWE, NTRU, Goppa, etc.),
but v0.1.0 operates at the broad-family level. Subtypes are
documented here for completeness but are not separated in the
metrics.

### 3.2 Type A: mathematical assumption dependency

**Components.** A configuration is a set of components. Each
component has a **primary_family** (the family anchoring its
primary requirement) and one or more **requirements** (functions
it must perform). Each requirement has a **primary** algorithm
and optional **substitutes**.

**Primary-Family Concentration (HHI).**

```

p_f = |{c : primary_family(c) = f}| / N
HHI = Σ_f p_f²

```

HHI measures how concentrated the declared primary-family
assignments are. HHI = 1.0 means all components share the same
primary family. HHI = 1/k means k families are equally represented.

**Family Failure Impact.**

A component is **capable under failure of family f** if every
requirement has at least one path (primary or substitute) whose
algorithm's family is not f:

```

Capable(c, f) := ∧_{r ∈ requirements(c)} [∃ a ∈ primary(r) ∪
substitutes(r) : family(a) ≠ f]

Impact(f) = |{c : ¬Capable(c, f)}| / N

```

Impact measures the fraction of components that lose required
capability if all algorithms in family f fail. This is a modeled
scenario, not a claim that such a failure is likely.

**HHI vs Impact.** HHI and Impact are conceptually independent.
HHI measures declared concentration. Impact measures functional
consequence of a modeled failure. They can coincide (symmetric
configurations, no substitutes) or diverge (substitutes from
different families).

### 3.3 Type B: implementation dependency

**Implementation.** Each component declares an **implementation**
identifier: a library, module, or build artifact.

**Implementation Exposure.**

```

Exposure(i) = |{c : implementation(c) = i}| / N

```

**Implementation Failure Impact.**

```

Impact_B(i) = |{c : implementation(c) = i}| / N

```

In v0.1.0, Exposure and Impact_B are **numerically equal** by
modeling assumption: no alternative implementation paths are
modeled. A component assigned to build i loses all capability if
i fails. This is a documented assumption, not a conceptual
identity.

### 3.4 Metrics and failure models

The tool (cryptodiversity 0.1.0) computes:
- HHI (Type A concentration).
- Impact per family (Type A consequence).
- Exposure per implementation (Type B concentration).
- Impact per implementation (Type B consequence, v0.1.0
  whole_library scope).
- Per-component capability under each family.

All metrics are unitless fractions. All computations are
deterministic.

---

## 4. Experimental Design

### 4.1 D-001: Baseline

**Question.** Do the 10 configurations C1-C10 produce the expected
HHI and Impact?

**Configurations.**
- C1: single LAT KEM.
- C2: single LAT SIG.
- C3: single COD KEM.
- C4: single component, ML-KEM + ML-DSA.
- C5: single component, ML-KEM + FN-DSA.
- C6: 3 components, LAT + COD with substitute.
- C7: 3 components, LAT + HASH with substitute.
- C8: 3 components, 3 families, no substitutes.
- C9: same as C8, shared build.
- C10: same as C8, independent builds.

**Expected outcomes.** For C1-C5 (single component, all
requirements met by LAT algorithms), HHI = 1.0 and Impact(LAT) =
1.0, since no non-LAT substitute exists. For C6-C7 (three
components across two families), HHI = 5/9 ≈ 0.556. For C8-C10
(three components across three families), HHI = 1/3 ≈ 0.333.

**Results.** All 10 configurations match expected values. The
critical case is C6: HHI = 5/9 ≈ 0.556, Impact(LAT) =
Impact(COD) = 1/3 ≈ 0.333.

*Note on data provenance.* The values reported here are verified
against `reports/d001_summary.json` (HHI values) and cross-
referenced from `reports/d002_summary.json` (Impact values for
C6, since C6_0 in D-002 is the C6 configuration of D-001). Full
per-configuration Impact values are in `reports/d001_baseline.json`.

**Observation.** C4 and C5 demonstrate that two algorithms from
the same family give the same HHI as one algorithm. Count does
not equal diversity.

### 4.2 D-002: Functional Resilience

**Question.** Can HHI remain constant while Impact changes, by
varying substitute family composition (not count)?

**Configurations.**
- C6_0: C without substitute.
- C6_1: C + HQC (COD).
- C6_2: C + Classic McEliece (COD).
- C6_3: C + HQC + Classic McEliece (both COD).

All configs have A (LAT), B (COD), C (LAT). Only C's substitutes
vary. C is the third component: its primary is LAT, and its
substitute set is what distinguishes the four variants.
`C capable(LAT) = True` iff C has at least one non-LAT path.

**Results.**

| Config | HHI    | Impact(LAT) | Impact(COD) | C capable(LAT) |
|--------|--------|-------------|-------------|-----------------|
| C6_0   | 0.5556 | 0.6667      | 0.3333      | False           |
| C6_1   | 0.5556 | 0.3333      | 0.3333      | True            |
| C6_2   | 0.5556 | 0.3333      | 0.3333      | True            |
| C6_3   | 0.5556 | 0.3333      | 0.3333      | True            |

**Observation.**
- HHI is constant (5/9) across all four configs.
- Impact(LAT) drops from 2/3 to 1/3 when a COD substitute is
  added.
- C6_1 = C6_2 = C6_3 in Impact — substitute count within the same
  family does not matter.
- C6_0 ≠ C6_1 — the presence of a cross-family substitute is the
  decisive factor.

**Interpretation.** Functional resilience is determined by
cross-family coverage, not by substitute count. HHI does not
capture this.

### 4.3 D-003: Implementation Concentration

**Question.** Is Type B an independent axis from Type A?

**Configurations.**
- C8: 3 independent builds.
- C9: 1 shared build for all components.
- C10: 3 builds (labeled with liboqs prefix).
- C9_var: A+B share a build, C has independent build.

**Results.**

Type A metrics are identical across all four configs:
- HHI = 1/3, Impact = 1/3 per family.

Type B metrics vary:

| Config | Implementation | Exposure | Impact |
|--------|----------------|----------|--------|
| C8     | build-a        | 1/3      | 1/3    |
| C8     | build-b        | 1/3      | 1/3    |
| C8     | build-c        | 1/3      | 1/3    |
| C9     | shared-build   | 1.0      | 1.0    |
| C10    | liboqs-build-a | 1/3      | 1/3    |
| C10    | liboqs-build-b | 1/3      | 1/3    |
| C10    | liboqs-build-c | 1/3      | 1/3    |
| C9_var | shared-build-ab| 2/3      | 2/3    |
| C9_var | independent-c  | 1/3      | 1/3    |

**Observation.**
- Type A is identical across all four configs.
- Type B varies from 1.0 (C9) to 1/3 per build (C8, C10) to
  2/3+1/3 (C9_var).
- Exposure = Impact_B numerically in v0.1.0, by modeling
  assumption. This is confirmed by the
  `exposure_equals_impact_numerically: true` flag in
  `reports/d003_summary.json`.

**Interpretation.** Type B is a structurally independent axis. A
configuration with low HHI can have maximal implementation
concentration. Exposure and Impact_B being numerically equal in
v0.1.0 is an artifact of the model, not a conceptual identity.

---

## 5. Results

### 5.1 Summary of findings

**Finding 1 (D-001).** Two algorithms from the same family give
the same HHI as one algorithm. Count diversity does not imply
family diversity.

**Finding 2 (D-001).** HHI and Impact can diverge when
substitutes exist. C6 (D-001) has HHI = 0.556 and Impact(LAT) =
Impact(COD) = 0.333.

**Finding 3 (D-002).** Substitute count within the same family
does not affect Impact. Substitute family does. C6_0 (no
substitute) has Impact = 2/3; C6_1 (one COD substitute) has
Impact = 1/3; C6_3 (two COD substitutes) also has Impact = 1/3.

**Finding 4 (D-003).** Type B (implementation concentration) is
an independent axis. Configurations with identical HHI can have
arbitrary Type B concentration, from 1.0 (single shared build) to
1/3 per build (independent builds).

### 5.2 What these findings imply

Organizations migrating to PQC should measure at least two
quantities:
- **HHI**: how concentrated are the primary-family assignments?
- **Type B Exposure**: how concentrated are the implementation
  dependencies?

Neither is a substitute for the other. A configuration with low
HHI can have high Type B Exposure, and vice versa.

Additionally, functional resilience (Impact) is not a function
of HHI alone. Substitute family composition matters.

---

## 6. Discussion

### 6.1 What "diversity" means

The three notions of diversity — count, family, implementation —
are often conflated. This paper shows they are independent.

A migration strategy that maximizes "algorithm count" may
minimize count diversity while leaving family and implementation
concentration high.

### 6.2 The role of substitutes

Substitutes from a different family are the only mechanism by
which Impact can decrease in v0.1.0. A substitute from the same
family does not help: it fails together with the primary.

This has a practical implication: adding ML-DSA as a "backup" for
ML-KEM is not a backup in the sense that matters for Type A
failure. ML-DSA and ML-KEM both depend on lattices.

### 6.3 Limits of the current model

The model has three explicit limits:

1. **Synthetic configurations only.** No real institutional data.
   The configurations are designed to isolate specific
   properties.
2. **Exposure == Impact_B in v0.1.0.** Because no alternative
   implementation paths are modeled, Exposure and Impact_B
   coincide numerically. The experiment does not test their
   numerical independence.
3. **Broad families only.** Subtypes (Module-LWE vs NTRU) are
   documented but not separated in the metrics. A future version
   may operate at subtype level.

### 6.4 What this paper does not claim

- That any configuration is "more secure".
- That HHI should be abandoned.
- That the three families are independent in all mathematical
  senses.
- That the model captures all forms of risk concentration.

---

## 7. Limitations and Future Work

### 7.1 Limitations

- Synthetic configurations (10 + 4 + 4 = 18 total, all defined in
  the paper).
- No real deployment data.
- Exposure == Impact_B numerically in v0.1.0.
- Whole-library scope only for Type B.
- Broad-family taxonomy only.
- Single tool implementation (cryptodiversity 0.1.0).

### 7.2 Future work

**v0.2.0:**
- Alternative implementation paths, breaking the Exposure ==
  Impact_B equality.
- Algorithm-to-module mapping, enabling algorithm_module scope.
- Build artifact scope.

**Beyond v0.2.0:**
- Subtype-level taxonomy (Module-LWE vs NTRU).
- Real institutional data.
- Multi-event analysis.
- Scaling beyond N = 18 configurations.

---

## 8. Conclusion

Counting algorithms is not enough. Organizations migrating to PQC
must measure:
- Family concentration (HHI).
- Functional resilience (Impact per family).
- Implementation concentration (Exposure per build).

The CryptoDiversity framework provides these metrics. Three
experiments (D-001, D-002, D-003) demonstrate that the metrics
are independent and that algorithm counting, HHI alone, or
functional resilience alone misses important dimensions of risk
concentration.

The paper's central claim is modest: **HHI and algorithm count
are insufficient proxies for cryptographic diversity**. The
framework is a step toward measuring what counting misses.

---

## Appendix A: Frozen records

- `reports/d001_frozen.md`
- `reports/d002_frozen.md`
- `reports/d003_frozen.md`

## Appendix B: Tool

- Source: `src/cryptodiversity/`
- Tests: `tests/` (128 tests)
- Configuration: `docs/crypto_taxonomy.md`
- Specification: `docs/tool_spec.md`

## Appendix C: Configurations

All 18 configurations used in this paper are defined in
`tests/fixtures/configs/`:
- C1, C2, C3, C4, C5, C6, C7, C8, C9, C10 (D-001)
- C6_0, C6_1, C6_2, C6_3 (D-002)
- D-003 reuses C8, C9, C10 from D-001 and adds C9_var.

## Appendix D: Numerical results

Full numeric results are in:
- `reports/d001_baseline.json`
- `reports/d002_baseline.json`
- `reports/d003_baseline.json`

Aggregated summaries (verified against the paper's tables) are in:
- `reports/d001_summary.json`
- `reports/d002_summary.json`
- `reports/d003_summary.json`

---

*Draft v0.1.0. Pre-review. Comments welcome.*
