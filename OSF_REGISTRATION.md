# Cryptographic Assumption Concentration: Beyond Algorithm Counting

---

**Registration DOI:** [10.17605/OSF.IO/PJ7XE](https://doi.org/10.17605/OSF.IO/PJ7XE)
**Registration Type:** OSF Preregistration (retrospective)
**Registry:** OSF Registries
**Date Created:** Dec 10, 2026, 8:46 AM
**Date Registered:** Dec 10, 2026, 8:46 AM
**License:** CC-By Attribution 4.0 International
**Contributor:** Samir Baladi

---

## Data / Analytic Code / Materials / Papers / Supplements

The following files were attached to this registration:

- `paper_cryptodiversity.md` (18.56 kB)
- `AsPredicted #330842.pdf` (167.45 kB)
- `README.md` (19.60 kB)
- `AUTHORS.md` (843 Bytes)
- `CHANGELOG.md` (1.54 kB)
- `CITATION.cff` (1.31 kB)
- `CONTRIBUTING.md` (1.71 kB)
- `DEPLOY.md` (1.49 kB)
- `INSTALL.md` (1.07 kB)
- `INVENTORY.md` (2.60 kB)
- `LICENSE` (2.22 kB)
- `SECURITY.md` (1.45 kB)
- `crypto_taxonomy.md` (9.7 kB)
- `tool_spec.md` (20.8 kB)
- Six publication figures (`figures/Figure_01_System_Model.png` through `figures/Figure_06_Implementation_Exposure.png`)

---

## Overview

### Research questions or hypotheses

**RQ1** — Does counting deployed cryptographic algorithms capture the level of diversity in cryptographic configurations?

**H1a** — Two algorithms from the same mathematical family yield the same Primary-Family Concentration (HHI) as a single algorithm.

**H1b** — Algorithm count is therefore an insufficient proxy for family diversity.

**RQ2** — Does Primary-Family Concentration (HHI) capture the functional resilience of a cryptographic configuration?

**H2a** — HHI can remain constant while Family Failure Impact changes when a substitute from a different family is added.

**H2b** — Adding multiple substitutes from the same family does not change Impact; substitute family, not substitute count, is the decisive factor.

**RQ3** — Is implementation concentration (Type B) an independent axis from mathematical family concentration (Type A)?

**H3a** — Configurations with identical HHI can have arbitrary implementation concentration (Implementation Exposure).

**H3b** — Type A and Type B are structurally independent and each requires its own measurement.

**RQ4** — What does algorithm counting miss?

**H4** — Two independent structural dimensions of risk concentration — family composition (Type A) and implementation distribution (Type B) — are missed by counting algorithms alone.

### Foreknowledge of data or evidence

**Analyses in this plan have been conducted already.** At least some of the analyses described in this analysis plan have been conducted by the authors, making this a retrospective registration.

### Explanation of foreknowledge and managing unintended influences

This OSF registration is retrospective. The three experiments (D-001, D-002, D-003) were executed before this registration was created, and their frozen records are already publicly available in the project repository and in the Figshare/Zenodo deposits cited in the Metadata step.

The original pre-registration for these experiments is AsPredicted #330,842 (https://aspredicted.org/vp7qa4.pdf, dated 2026-12-09), which was filed before the experiments were conducted. This OSF entry is a retrospective registration intended to:

(a) provide a structured, machine-readable record of the research questions, design, and analysis plan as they were actually implemented;

(b) make the relationship between the pre-registered plan (AsPredicted #330,842) and the executed experiments (D-001, D-002, D-003) explicit and auditable;

(c) document the scope limits of v0.1.0 (synthetic configurations only; Exposure == Impact_B by modeling assumption; broad-family taxonomy only).

To reduce the risk of unintended influences on conclusions:

1. All three experiments were run on synthetic configurations designed to isolate specific structural properties. No real institutional data was used.

2. All numeric results are frozen in JSON records (`reports/d001_summary.json`, `d002_summary.json`, `d003_summary.json`) that predate this registration.

3. The test suite (148 tests, 94% statement coverage) was written against the expected behavior of the metrics, not against the observed values, so that the tests validate the model rather than fit the data.

4. The paper draft (`docs/paper_cryptodiversity.md`) reports every number against its frozen source record, with data provenance notes for any values cross-referenced from a different experiment.

5. The scope limits are stated explicitly in the Abstract, in Section 6.3 (Limits of the current model), and in Section 7.1 (Limitations), so that no claim extends beyond what the synthetic configurations demonstrate.

No part of the executed analysis contradicts the AsPredicted #330,842 plan. Any divergence between the pre-registered plan and the executed analysis is documented in the paper's "Data provenance" note (Section 4.1).

Because this is a retrospective registration, it does not provide the same pre-data protection against analysis flexibility that a true preregistration would. It should be cited as a transparent record of the executed analyses, not as evidence of pre-registered predictions.

---

## Research Design

### Study type

**Simulation study:** Using existing or synthetic data to assess performance of a model, mimic operation of an existing or proposed system, or predict possible outcomes in a controlled context. This may include demonstration of methods, many varieties of modeling, prediction of policy impacts, simulating behavior or outcomes in a population, and other designs.

### Intention for causal interpretation

**No causal relationship inferred:** This study is not intended to inform a causal relationship.

### Blinding of experimental treatments

**No blinding is involved.**

### Additional blinding during research or analysis

No blinding procedures apply. The study uses synthetic configurations and deterministic computations. The metric implementations are validated against 148 automated tests, which fix the expected behavior of the metrics before any configuration is analyzed. This decouples test design from observed results, but it is not blinding in the experimental sense.

### Study design

The study is a simulation over 18 synthetic cryptographic configurations. Each configuration is a set of components, each with a declared primary family (LAT, COD, HASH), one or more functional requirements (kem, sig), a primary algorithm, optional substitute algorithms, and an implementation identifier.

**Design parameters:**

- 18 configurations total:
  - C1–C10 (D-001, baseline): 10 configurations varying family composition and substitute presence.
  - C6_0–C6_3 (D-002, functional resilience): 4 variants of C6 differing only in the substitute family of the third component.
  - C8, C9, C10, C9_var (D-003, Type B isolation): 4 configurations with identical Type A (HHI = 1/3) but varying implementation distribution.

- Within-configuration structure: each configuration is a complete assignment of components to families and implementations. There is no between- vs. within-subject distinction because there are no human subjects; the unit of analysis is the configuration.

- Conditions are not randomly assigned. Configurations are designed a priori to isolate specific structural properties:
  - D-001 varies family composition while holding the component count constant.
  - D-002 varies substitute family while holding the primary family and component count constant.
  - D-003 varies implementation distribution while holding the family composition constant.

- Metrics computed per configuration:
  - HHI (Primary-Family Concentration)
  - Impact per family (Family Failure Impact)
  - Exposure per implementation (Implementation Exposure)
  - ImplImpact per implementation (Implementation Failure Impact, v0.1.0 scope)
  - Per-component capability under each family.

- Failure model: "failure" of a family or implementation is a modeled scenario used to compute Impact, not an observed event. For each scenario, a component is capable if every requirement has at least one path (primary or substitute) whose algorithm family (or implementation) is not the failed one.

- Reproducibility: all 18 configurations are defined as JSON files in `tests/fixtures/configs/`. All results are frozen in `reports/d001_summary.json`, `d002_summary.json`, and `d003_summary.json`. Re-running the metric implementations on the frozen configurations reproduces the frozen summaries exactly.

- Counterbalancing: not applicable (no subjects, no order effects).

**Attached files:** `README.md`, `crypto_taxonomy.md`, `paper_cryptodiversity.md`, `tool_spec.md`, `LICENSE`, `CHANGELOG.md`.

### Randomization

No randomization is used. Configurations are designed deterministically to isolate specific structural properties (family composition, substitute family, implementation distribution). The computations are deterministic and reproducible from the frozen JSON records.

---

## Sampling

### Data collection procedures

This study does not collect new data from human participants or from external sources. The "data" are 18 synthetic cryptographic configurations, defined a priori as JSON configuration files in the project repository (`tests/fixtures/configs/`). Each configuration is constructed by the authors to isolate a specific structural property of interest.

**Sampling strategy:** purposive (non-probabilistic) construction. The 18 configurations are not sampled from a population; they are designed to satisfy explicit structural criteria.

**Design principles:**

- D-001 (10 configurations, C1–C10): vary family composition and substitute presence while holding the number of components constant. Purpose: establish baseline HHI/Impact behavior across the three broad families.

- D-002 (4 configurations, C6_0–C6_3): hold the primary families and component count constant, vary only the substitute family of one component. Purpose: isolate the effect of substitute family composition on Impact, holding HHI constant by construction.

- D-003 (4 configurations: C8, C9, C10, C9_var): hold family composition constant (HHI = 1/3), vary only the implementation distribution. Purpose: isolate Type B (implementation concentration) from Type A (family concentration).

**Inclusion criteria for a configuration:**

- Well-formed JSON matching the configuration schema (`docs/tool_spec.md`).
- Passes structural validation (`load_config`) and semantic validation (`validate_config`, 17 error codes).
- Serves a specified role in D-001, D-002, or D-003 (documented in `tests/fixtures/configs/` and in `reports/README.md`).

**Exclusion criteria:**

- Configurations that fail validation (used only as negative test fixtures in `tests/fixtures/configs/invalid/`, not as study units).
- Configurations that duplicate the structural role of an existing configuration.

**Source:** all configurations are generated by the authors from the taxonomy in `docs/crypto_taxonomy.md`. No external dataset is used.

**Expected duration of "data collection":** not applicable — the configurations are static JSON files that predate the study. The "collection" step was the authoring of the 18 JSON files, which is documented in the project's git history.

**Data preparation:** the frozen records (`reports/d001_summary.json`, `d002_summary.json`, `d003_summary.json`) were generated by running the metric implementations on the 18 configurations. The metrics are deterministic; re-running the scripts reproduces the frozen records exactly (verified by `scripts/run_d001_baseline.py`, `run_d002_resilience.py`, `run_d003_type_b.py`).

### Sample size

**Unit of analysis:** the configuration (not a component within a configuration).

**Sample size:** 18 configurations total.

**Distribution across experiments:**

- D-001 (baseline): 10 configurations (C1–C10).
- D-002 (functional resilience): 4 configurations (C6_0–C6_3).
- D-003 (Type B isolation): 4 configurations (C8, C9, C10, C9_var).

**Note:** C8, C9, and C10 are used in both D-001 and D-003. Counting unique configurations across all three experiments gives 18 (10 + 4 + 4), not 10 + 4 + 4 + 3 = 21. The reuse is intentional and documented in Appendix C of the paper.

Within each configuration, the number of components varies (N = 1 for C4 and C5; N = 3 for the remaining configurations). Component-level metrics (HHI, Impact, Exposure) are computed per configuration and are therefore not affected by the unequal number of components across configurations.

Sample sizes are equal within each experiment:

- D-001: 10 configurations, each evaluated independently.
- D-002: 4 configurations, each evaluated independently.
- D-003: 4 configurations, each evaluated independently.

There is no clustering, no multi-level structure, and no nesting of sample sizes across levels.

### Sample size rationale

No power analysis is performed, and no inferential statistics are used. The study is a simulation of structural properties, not a hypothesis test on a sample drawn from a population.

The sample size is determined by the design requirement that each experiment isolate a specific structural property:

- D-001 needs at least one configuration per family (LAT, COD, HASH) and at least one configuration per (count, family) combination to demonstrate that count != diversity. This requires the 10 configurations C1–C10.

- D-002 needs at least one baseline (no substitute) and at least one cross-family substitute variant, plus at least one same-family substitute variant, to isolate the effect of substitute family. This requires the 4 configurations C6_0–C6_3.

- D-003 needs configurations with identical Type A (HHI = 1/3) but different Type B distributions. This requires at least three distinct implementation patterns (all independent, all shared, mixed) plus a mixed variant to demonstrate the intermediate case. This requires the 4 configurations C8, C9, C10, C9_var.

The number 18 is therefore the minimum size that satisfies the design constraints, not a sample size chosen for statistical power. Adding more configurations from the same families would not change the qualitative findings; the paper's claims are structural, not statistical.

### Starting and stopping rules

This study does not generate new data over time, so conventional starting and stopping rules do not apply. However, the following decision rules governed when each experiment was declared closed:

**Starting rule:** an experiment began when its configuration set was fully specified (all JSON files written and passing validation) and the metric implementations were verified against the automated test suite (148 tests). No configuration was added or modified after this point.

**Stopping rule:** an experiment was declared CLOSED when:

1. All its configurations had been analyzed by the frozen metric implementations.
2. The results had been written to the frozen summary JSON (`reports/dXXX_summary.json`).
3. The results had been cross-checked against the expected values documented in the experiment's design (D-001, D-002, D-003 specifications in the paper's Experimental Design section).
4. Any discrepancies between expected and observed values had been resolved or documented as a modeling limit.

No experiment was reopened after being declared CLOSED. The status is recorded in `reports/README.md` (section "Experiments — status snapshot") and in the paper (Section 4).

The three experiments D-001, D-002, and D-003 are CLOSED as of v0.1.0. Open questions that would require new configurations (alternative implementation paths, subtype taxonomy, scaling beyond N = 18) are documented as future work in v0.2.0 and are not modifications of the closed experiments.

---

## Variables

### Manipulated variables

No randomization is used. The "manipulated" variables in this study are design parameters of the synthetic configurations, set by the authors to isolate specific structural properties. They are not treatment arms assigned to subjects.

**Design parameters varied across configurations:**

1. **Component count (N):**
   - Levels: N = 1 (C4, C5); N = 3 (all other configurations).

2. **Primary family composition:**
   - Levels: single-family (C1–C5), two-family (C6, C7), three-family (C8, C9, C10, C9_var).

3. **Substitute presence and family (D-002 only):**
   - Levels: no substitute (C6_0); one COD substitute (C6_1); one COD substitute, different algorithm (C6_2); two COD substitutes (C6_3).
   - All four variants hold the primary families and component count constant; only the substitute set of the third component varies.

4. **Implementation distribution (D-003 only):**
   - Levels: fully independent (C8, C10: three distinct builds); fully shared (C9: one shared build); mixed (C9_var: one shared build for two components, one independent build for the third).
   - All four variants hold family composition constant (HHI = 1/3); only the implementation assignment varies.

These parameters are not randomly assigned. Each configuration is constructed a priori to satisfy a specific structural criterion, as documented in `tests/fixtures/configs/` and in the study design section of this registration.

### Measured variables

The measured (computed) variables are derived metrics per configuration. All are unitless fractions in [0, 1] and are deterministic functions of the configuration.

**Outcome measures:**

1. **HHI (Primary-Family Concentration):**
   - Type: continuous, [0, 1].
   - Definition: sum over families f of p_f^2, where p_f = (number of components with primary_family = f) / N.
   - Range: 1/N (maximally spread across N families) to 1.0 (all components on one family).

2. **Impact(f) (Family Failure Impact), for each family f:**
   - Type: continuous, [0, 1].
   - Definition: fraction of components that lose required capability if all algorithms in family f fail.
   - Capability: component c is capable under failure of family f iff every requirement r of c has at least one path (primary or substitute) whose algorithm family is not f.

3. **Exposure(i) (Implementation Exposure), for each implementation i:**
   - Type: continuous, [0, 1].
   - Definition: fraction of components whose implementation is i.

4. **Impact_B(i) (Implementation Failure Impact), for each implementation i:**
   - Type: continuous, [0, 1].
   - Definition: fraction of components that lose required capability if implementation i fails.
   - Note: in v0.1.0, Exposure(i) = Impact_B(i) numerically by modeling assumption (no alternative implementation paths).

**Per-component derived variables (intermediate, not outcomes):**

5. **Capable(c, f):**
   - Type: boolean, per (component, family) pair.
   - Definition: true iff every requirement r of c has at least one path (primary or substitute) whose algorithm family is not f.

**Predictors used for subsetting:**

6. Experiment ID: D-001, D-002, D-003 (categorical).
7. Configuration ID: C1–C10, C6_0–C6_3, C8, C9, C10, C9_var (categorical).
8. Primary family of each component: LAT, COD, HASH (categorical).
9. Implementation identifier per component: string (categorical).

No covariates are used. No variables are excluded from analysis. No subsetting is applied beyond grouping by experiment.

### Indices

HHI, Impact, Exposure, and ImplImpact are already derived indices; no further combination into composite indices is performed. Their definitions follow.

**HHI (Primary-Family Concentration):**

For a configuration with N components, let

```

p_f = |{c : primary_family(c) = f}| / N

```

for each family f in {LAT, COD, HASH}.

```

HHI = sum_f p_f^2

```

Interpretation:

- HHI = 1.0: all components share one primary family
- HHI = 1/k: k families equally represented
- HHI = 1/N: N distinct families, one component each

**Family Failure Impact:**

```

Capable(c, f) :=
AND over r in requirements(c) of
[ EXISTS a in primary(r) UNION substitutes(r) : family(a) != f ]

Impact(f) = |{c : NOT Capable(c, f)}| / N

```

Interpretation:

- Impact(f) = 0: every component retains capability if family f fails
- Impact(f) = 1: every component loses capability if family f fails

**Implementation Exposure:**

```

Exposure(i) = |{c : implementation(c) = i}| / N

```

**Implementation Failure Impact:**

```

Impact_B(i) = |{c : implementation(c) = i}| / N

```

**Note:** in v0.1.0, Impact_B(i) = Exposure(i) by construction because no alternative implementation paths are modeled. A component assigned to implementation i loses all capability if i fails.

No index is computed by combining HHI with Impact, or Exposure with ImplImpact. The two axes are analyzed separately, as the paper's central claim is that they are structurally independent.

---

## Analysis Plan

### Statistical models

No inferential statistical model is used. The study is a deterministic simulation: for each configuration, the metrics (HHI, Impact, Exposure, ImplImpact) are computed exactly from the configuration's structural properties. There is no sampling variability, no error term, and no population to infer about.

The "model" in this study is the metric definition itself, not a statistical estimator. The evaluation procedure for each hypothesis is a deterministic comparison between computed values across configurations.

**Hypothesis-to-comparison mapping:**

**H1a (count != family diversity):** Compare HHI(C4) and HHI(C5) to HHI(C1). Predicted: HHI(C4) = HHI(C5) = HHI(C1) = 1.0, despite C4 and C5 each containing two algorithms.

**H1b (algorithm count is insufficient proxy):** Follows from H1a: equal HHI across different algorithm counts demonstrates that count does not determine HHI.

**H2a (HHI constant while Impact changes):** Compare HHI(C6_0) to HHI(C6_1..C6_3). Predicted: HHI identical across all four (5/9 ≈ 0.556). Compare Impact(LAT)(C6_0) to Impact(LAT)(C6_1..C6_3). Predicted: Impact(LAT) drops from 2/3 to 1/3 when one cross-family (COD) substitute is added.

**H2b (substitute family, not count, is decisive):** Compare Impact(LAT)(C6_1) to Impact(LAT)(C6_2) and Impact(LAT)(C6_3). Predicted: Impact(LAT) identical across C6_1, C6_2, C6_3 (all 1/3), even though C6_3 has two COD substitutes rather than one.

**H3a (Type A and Type B independent):** Compare HHI and Impact across C8, C9, C10, C9_var. Predicted: HHI identical (1/3) across all four. Compare Exposure across the same four. Predicted: Exposure varies from 1/3 per build (C8, C10) to 1.0 (C9) to mixed 2/3 + 1/3 (C9_var).

**H3b (Type A and Type B structurally independent):** Follows from H3a: identical Type A across configurations with arbitrary Type B demonstrates structural independence.

**H4 (what algorithm counting misses):** Synthesis of H1–H3: two independent structural dimensions (family composition and implementation distribution) are invisible to algorithm counting.

**Positive controls:** C1, C2, C3 (single-family, single-component) serve as positive controls: HHI = 1.0 and Impact(family) = 1.0 are expected by construction, and serve as a check that the metric implementations behave correctly on trivial cases.

**Negative controls:** Not applicable. There is no treatment/control structure.

**Manipulation checks:** Not applicable. The configurations are fixed by design.

**Convergence criteria:** Not applicable. The computations are exact and terminate in a single pass.

**Tests of model assumptions:** The relevant assumption is internal consistency of the metric implementations, verified by the automated test suite (148 tests, 94% statement coverage). Specific consistency checks:

- HHI(C1) = HHI(C2) = HHI(C3) = HHI(C4) = HHI(C5) = 1.0 (single-family configurations).
- HHI(C8) = HHI(C9) = HHI(C10) = HHI(C9_var) = 1/3 (three-family configurations).
- Exposure(i) = Impact_B(i) for every i (v0.1.0 modeling assumption).

These checks are exercised by `test_ground_truth.py`, `test_independence.py`, and `test_taxonomy_consistency.py`.

### Transformations

No transformations are applied. All metrics are already unitless fractions in [0, 1] and are used in their raw computed form.

Categorical variables (experiment ID, configuration ID, primary family, implementation identifier) are used as labels for grouping and display only; they are not entered into any statistical model.

No centering, scaling, recoding, or normalization is performed. The metric definitions are scale-invariant by construction (they are ratios of counts to N).

### Inference criteria

No inferential criteria (p-values, Bayes factors, fit indices) are used. Inferences are deterministic: a hypothesis is evaluated by comparing computed metric values across configurations against pre-specified predictions.

**Decision criteria:**

- A hypothesis is supported if the computed metric values match the predicted values to within floating-point precision (|observed - predicted| < 1e-9).
- A hypothesis is not supported if the computed values diverge from the predicted values, or if a predicted equality fails.

There are no one-tailed vs. two-tailed tests, because there are no statistical tests.

No multiple-comparison correction is needed, because there are no significance tests. The number of comparisons is fixed by the design (one per hypothesis), and the predicted outcomes are stated before the values are computed. In the retrospective context of this registration, the predictions are the values that were recorded in the frozen summary JSONs (`reports/dXXX_summary.json`); the paper reports the computed values side by side with the predictions.

**Scope of inference:**

- Inferences are limited to the 18 synthetic configurations included in this study.
- No inference is made about populations, deployment contexts, or real institutions.
- The paper explicitly states (Section 8) that the central claim is modest: "HHI and algorithm count are insufficient proxies for cryptographic diversity." The claim is about the metric, not about any real cryptographic system.

### Data inclusion and exclusion

No observations are excluded. All 18 configurations are included in the analysis of their respective experiments.

**Inclusion criteria (applied at design time, not at analysis time):**

- Configuration is valid JSON matching the schema.
- Configuration passes structural validation (`load_config`) and semantic validation (`validate_config`).
- Configuration has a defined role in D-001, D-002, or D-003.

**Exclusion criteria (applied at design time, not at analysis time):**

- Configurations in `tests/fixtures/configs/invalid/` are used only as negative test fixtures, not as study units.
- No configuration was excluded from the study after being assigned to an experiment.

**Outliers:**

- Not applicable. All computed values are deterministic functions of the configurations. There is no notion of a statistical outlier.
- Any configuration that produced an unexpected metric value was treated as a bug in the metric implementation and investigated; no such case remained at the time of freezing the records.

All observations (all 18 configurations) are used in the analysis. No subsetting is performed.

### Missing data

There is no missing data. All configurations are fully specified by construction, and all metric values are computed exactly. No imputation, exclusion, or handling of missing values is required.

If a configuration failed validation, it would be excluded before analysis (not treated as missing data); however, all 18 configurations in the study passed validation at the time of freezing. The invalid fixtures are used only in the test suite and are not part of the study.

### Other planned analysis

**Secondary analyses (already reported in the paper):**

1. **Scope documentation:** the paper documents the limits of v0.1.0 (Section 7) — synthetic configurations only, Exposure == Impact_B by construction, whole-library scope for Type B, broad-family taxonomy only. These are not analyses but documented scope statements intended to prevent overgeneralization.

2. **Data provenance:** every numeric value reported in the paper is traced to its frozen source record (`reports/dXXX_summary.json` or `reports/dXXX_baseline.json`). Where a value is cross-referenced from a different experiment (e.g., Impact values for C6 in D-001 cross-referenced from `d002_summary.json`), this is stated explicitly in the paper (Section 4.1, Data provenance note).

3. **Test coverage as a validity check:** the automated test suite (148 tests, 94% statement coverage) is reported as evidence that the metric implementations behave as specified. The coverage number is not a claim about the correctness of the model, only about the extent to which the implementations have been exercised by tests.

**Exploratory analyses:**

- None planned. The study is closed at v0.1.0 (D-001, D-002, D-003), and open questions (alternative implementation paths, subtype taxonomy, scaling beyond N = 18) are listed as future work in v0.2.0, not as analyses of the current data.

---

## Other

### Context and additional information

**Relationship to other registrations and archives**

This OSF registration is one of four public records for CryptoDiversity v0.1.0. The relationship between them is:

1. **AsPredicted #330,842** (https://aspredicted.org/vp7qa4.pdf, dated 2026-12-09): the original pre-registration, filed before the experiments were executed. It covers D-001, D-002, and D-003. This is the primary pre-registration of record for the study.

2. **OSF registration (this record):** a retrospective registration that documents the research questions, design, sampling, variables, and analysis plan as they were actually implemented, and makes the relationship between the AsPredicted plan and the executed experiments explicit and auditable.

3. **Zenodo DOI 10.5281/zenodo.25034665** (https://doi.org/10.5281/zenodo.25034665): archival deposit of the paper, code, figures, and frozen records.

4. **Figshare DOI 10.6084/m9.figshare.35273260** (https://doi.org/10.6084/m9.figshare.35273260): archival deposit of the paper and supporting materials.

No part of the executed analysis contradicts the AsPredicted #330,842 plan. Any divergence between the pre-registered plan and the executed analysis is documented in the paper's Data provenance note (Section 4.1).

**Status of the experimental series**

The three experiments D-001, D-002, and D-003 are CLOSED as of v0.1.0. No experiment is reopened after being declared CLOSED. The status is recorded in:

- `reports/README.md` (section "Experiments — status snapshot")
- the paper (Section 4 and Section 7)

Open questions that would require new configurations (alternative implementation paths, subtype taxonomy, scaling beyond N = 18) are listed as future work for v0.2.0 and beyond. They are not modifications of the closed experiments, and they are not commitments. They are open research opportunities documented for transparency.

**What this study does not claim**

To prevent overgeneralization, the following are explicitly out of scope for v0.1.0 and are not claimed anywhere in the paper or in this registration:

- That real institutional data was analyzed.
- That HHI should be abandoned.
- That the three families (LAT, COD, HASH) are independent in all mathematical senses (only that they are conventionally distinct).
- That Exposure and Impact_B are numerically independent in v0.1.0 (they are equal by construction; see Variables section).
- That any specific configuration is "more secure".
- That the model captures all forms of risk concentration.
- A forecast of a cryptographically relevant quantum computer (CRQC) date.
- Production deployment or operational readiness.
- A general-purpose cryptographic inventory tool.

**Relationship to the paper**

The paper (`docs/paper_cryptodiversity.md`) is the primary narrative document. It reports:

- The research questions and their motivation.
- The two-axis framework (Type A and Type B).
- The formal definitions of HHI, Impact, Exposure, and ImplImpact.
- The design of D-001, D-002, and D-003.
- The results, with every numeric value traced to its frozen source record.
- The limitations (Section 6.3 and Section 7.1).
- The scope statements (Section 6.4 and Section 7).

This OSF registration is intended to be read alongside the paper, not as a replacement for it.

**Ethics and human subjects**

This study does not involve human subjects, animal subjects, or personal data. No ethics approval is required.

**Funding**

No external funding was received for this study.

**Conflicts of interest**

The author declares no competing interests.

**Key references**

- NIST FIPS 203 (ML-KEM), FIPS 204 (ML-DSA), FIPS 205 (SLH-DSA), 2024.
- NIST HQC selection (2025), code-based fallback.
- Mosca, M. (2018). Cybersecurity in an era with quantum computers: will we be ready? IEEE Security & Privacy.
- NIST IR 8547 (2024). Transition to Post-Quantum Cryptography Standards.
- ETSI TR 104 016. Post-Quantum Cryptography.
- Herfindahl-Hirschman Index (HHI) as a concentration measure.
- Herroelen, W., & Leus, R. (2005). Project scheduling under uncertainty. European Journal of Operational Research.

Full citations are in the paper's Related Work section and in `CITATION.cff`.

**Reproducibility statement**

All computations in the study are deterministic and are reproducible from the frozen JSON records:

- `reports/d001_baseline.json`, `d001_summary.json`
- `reports/d002_baseline.json`, `d002_summary.json`
- `reports/d003_baseline.json`, `d003_summary.json`

Re-running the scripts (`scripts/run_d001_baseline.py`, `run_d002_resilience.py`, `run_d003_type_b.py`) on the 18 configurations in `tests/fixtures/configs/` reproduces the frozen summaries exactly. The automated test suite (148 tests, 94% statement coverage) verifies the metric implementations against pre-specified expected behavior.

---

## Metadata

### Contributors

Samir Baladi

### Resource type

No resource type

### Description

# CryptoDiversity — Registration Description

This registration documents the research design of CryptoDiversity, a framework for measuring two independent axes of cryptographic dependency during the post-quantum migration of PKI-related data:

- **Type A**: mathematical assumption family (LAT, COD, HASH).
- **Type B**: software implementation (builds, libraries, artifacts).

## Research question

Under joint temporal and operational uncertainty, does counting deployed algorithms or measuring family concentration alone capture the level of diversity and resilience in cryptographic configurations?

## Central hypothesis

Algorithm counting and family concentration (HHI) are insufficient proxies for cryptographic diversity. Two independent structural dimensions — family composition (Type A) and implementation distribution (Type B) — must be measured separately.

## Planned experiments

- **D-001 (Baseline)**: HHI and Impact on 10 synthetic configurations (C1–C10).
- **D-002 (Functional Resilience)**: HHI vs Impact on C6 variants (C6_0–C6_3) with varying substitute family composition.
- **D-003 (Type B Isolation)**: Type A vs Type B on C8, C9, C10, C9_var.

## Scope (v0.1.0)

- 18 synthetic configurations.
- 3 broad families, 6 algorithms, 6 function bindings.
- Type B measured at `whole_library` scope only.
- Exposure == Impact_B numerically in v0.1.0 by modeling assumption (no alternative implementation paths).

## Out of scope (v0.1.0)

- Real institutional data.
- Alternative implementation paths.
- Algorithm-to-module mapping.
- Subtype-level taxonomy (Module-LWE vs NTRU).
- Scaling beyond N = 18.

These are documented as open research opportunities for v0.2.0, not commitments.

## Pre-registration relationship

This OSF registration complements the AsPredicted #330,842 pre-registration (https://aspredicted.org/vp7qa4.pdf, dated 2026-12-09). Both cover D-001, D-002, and D-003.

## Materials

- Source code, tests, and frozen records: see linked repository.
- Zenodo DOI: https://doi.org/10.5281/zenodo.25034665
- Figshare DOI: https://doi.org/10.6084/m9.figshare.35273260

### Registration Type

OSF Preregistration

### Registry

OSF Registries

### Date Created

Dec 10, 2026, 8:46 AM

### Date registered

Dec 10, 2026, 8:46 AM

### Subjects

Computer Sciences, Information Security, Physical Sciences and Mathematics

### Tags

Assumption Concentration, Classic McEliece, Code-Based Cryptography, Cross-Family Substitution, Cryptographic Agility, Cryptographic Diversity, Failure Exposure, Hash-Based Signatures, Herfindahl–Hirschman Index (HHI), HQC, Implementation Diversity, Lattice-Based Cryptography, Mathematical Assumption Concentration, Mathematical Assumption Diversity, Post-Quantum Cryptography (PQC), Post-Quantum Migration, Risk Concentration, Shared Library Dependency, Single Point of Failure

### Affiliated Institutions

No affiliated institutions

### Funder Names

No information

### Language

No language

### License

CC-By Attribution 4.0 International

### Registration DOI

10.17605/OSF.IO/PJ7XE

---

## Citations

### APA

Baladi, S. (2026, December 10). Cryptographic Assumption Concentration: Beyond Algorithm Counting. OSF. https://doi.org/10.17605/OSF.IO/PJ7XE

### MLA

Baladi, Samir. "Cryptographic Assumption Concentration: Beyond Algorithm Counting." OSF, 10 Dec. 2026. Web.

### Chicago

Baladi, Samir. 2026. "Cryptographic Assumption Concentration: Beyond Algorithm Counting." OSF. December 10. doi:10.17605/OSF.IO/PJ7XE.

### BibTeX

```bibtex
@misc{baladi2026cryptodiversity_osf,
  author       = {Baladi, Samir},
  title        = {{Cryptographic Assumption Concentration: Beyond Algorithm Counting}},
  year         = {2026},
  month        = dec,
  day          = {10},
  publisher    = {OSF},
  doi          = {10.17605/OSF.IO/PJ7XE},
  url          = {https://doi.org/10.17605/OSF.IO/PJ7XE},
  note         = {OSF Preregistration (retrospective)}
}
```

---

Source: Center for Open Science · OSF Registries
Retrieved: 2026-12-10
