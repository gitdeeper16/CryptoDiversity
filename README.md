<div align="center">

# CryptoDiversity

### Cryptographic Assumption Concentration and Dependency Risk Analysis

*Beyond algorithm counting: measuring what algorithm counts miss.*

[![Version](https://img.shields.io/badge/Version-0.8.0-orange)](CHANGELOG.md)
[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://python.org)
[![Zenodo DOI (v0.8.0)](https://img.shields.io/badge/Zenodo%20v0.8.0-10.5281%2Fzenodo.25122296-orange)](https://doi.org/10.5281/zenodo.25122296)
[![Zenodo (all versions)](https://img.shields.io/badge/Zenodo-all%20versions-blue)](https://doi.org/10.5281/zenodo.25034664)
[![Figshare DOI](https://img.shields.io/badge/Figshare-10.6084%2Fm9.figshare.35273260-blue)](https://doi.org/10.6084/m9.figshare.35273260)
[![OSF](https://img.shields.io/badge/OSF-10.17605%2FOSF.IO%2FPJ7XE-purple)](https://doi.org/10.17605/OSF.IO/PJ7XE)
[![PyPI](https://img.shields.io/badge/PyPI-cryptodiversity-blue?logo=pypi&logoColor=white)](https://pypi.org/project/cryptodiversity/)
[![AsPredicted](https://img.shields.io/badge/AsPredicted-330842-blue)](https://aspredicted.org/vp7qa4.pdf)
[![Tests](https://img.shields.io/badge/tests-571%20passed-brightgreen)](#testing-and-verification)
[![License: CC BY 4.0](https://img.shields.io/badge/Docs-CC%20BY%204.0-lightgrey)](https://creativecommons.org/licenses/by/4.0/)
[![License: MIT](https://img.shields.io/badge/Code-MIT-yellow.svg)](LICENSE)
[![ORCID](https://img.shields.io/badge/ORCID-0009--0003--8903--0029-a6ce39?logo=orcid&logoColor=white)](https://orcid.org/0009-0003-8903-0029)
[![Status](https://img.shields.io/badge/Status-v0.8.0%20current-brightgreen)](CHANGELOG.md)
[![Final Release](https://img.shields.io/badge/Final%20Release-v0.8.0-blueviolet)](#final-release-notice)

</div>

---

> [!IMPORTANT]
> **Status (v0.8.0, current, final release of the v0.x series).** v0.8.0 introduces **migration scheduling**: a deterministic, declared model that produces a migration schedule from measured cryptographic dependency risk and declared operational inputs. The **V8-01** experiment (four scenarios A/B/C/D) shows that priority ≠ scheduled order, that dependencies and resources constrain execution, and that infeasible schedules are detected (E71). **571 automated tests pass** (86% coverage).
>
> **What does not exist yet:** real institutional data, dependency *discovery* (only declared and possible lists), probabilities on possible dependencies, partial implementation failure, dynamic dependency changes beyond declared intervals, security-independence proofs, a composite security score, and scaling beyond 18 synthetic configurations. These are open research opportunities, not commitments.
>
> **Scope:** all conclusions apply to the 18 synthetic configurations and do not generalize beyond their stated scenarios. See [`reports/README.md`](reports/README.md) for scope, results and limits, and the [Final Release Notice](#final-release-notice) at the end of this document.

## Contents

- [Overview](#overview)
- [Central question](#central-question)
- [Version history](#version-history)
- [Two-axis framework](#two-axis-framework)
- [Scope](#scope)
- [What is measured vs. what is claimed](#what-is-measured-vs-what-is-claimed)
- [Key results](#key-results)
- [Mobile reports view](#mobile-reports-view)
- [Figures](#figures)
- [Methodological choices](#methodological-choices)
- [Experimental programme](#experimental-programme)
- [Installation](#installation)
- [Quickstart](#quickstart)
- [Repository structure](#repository-structure)
- [Testing and verification](#testing-and-verification)
- [What this repository does not claim](#what-this-repository-does-not-claim)
- [Threats to validity](#threats-to-validity)
- [Related work](#related-work)
- [Citation](#citation)
- [Author](#author)
- [Pre-registration](#pre-registration)
- [License](#license)
- [Final Release Notice](#final-release-notice)

---

## Overview

**CryptoDiversity** studies how cryptographic diversity is measured during the **post-quantum migration of PKI-related data**, under joint temporal and operational uncertainty. It provides a research framework for answering one precise question:

> Does counting deployed algorithms, or measuring family concentration alone, capture the level of diversity and resilience in cryptographic configurations?

The framework separates two independent axes:

- **Type A:** mathematical assumption family (LAT, COD, HASH).
- **Type B:** software implementation (builds, libraries, artifacts).

It provides a taxonomy, a validation layer (E01 to E74), twelve metrics, a Python package, and twelve frozen experiments.

## Central question

> Under joint temporal and operational uncertainty, does counting deployed algorithms or measuring family concentration alone capture the level of diversity and resilience in cryptographic configurations?

**Core contribution:** *Two-Axis Cryptographic Dependency Measurement with temporal and scheduling extensions.*

- A migration method asks: *which algorithm should we deploy?*
- **CryptoDiversity** asks: *does deploying multiple algorithms actually reduce risk concentration, does that concentration change over time, and in what order should migration proceed?*

## Version history

| Version | Adds | Experiment | Zenodo DOI |
|---|---|---|---|
| **v0.1.0** | Baseline metrics: HHI, Impact (Type A); Exposure, ImplImpact (Type B) | D-001, D-002, D-003 | [10.5281/zenodo.25034665](https://doi.org/10.5281/zenodo.25034665) |
| **v0.2.0-alpha** | Alternative implementation paths | D-004 | n/a |
| **v0.2.0-beta** | Dependency-aware resilience, total implementation failure, shared dependencies | D-005, D-006, BETA-05 | [10.5281/zenodo.25080175](https://doi.org/10.5281/zenodo.25080175) |
| **v0.3.0** | Dependency uncertainty bounds (`Impact_min`, `Impact_max`); declared vs. possible dependencies | V3-05 | [10.5281/zenodo.25081572](https://doi.org/10.5281/zenodo.25081572) |
| **v0.4.0** | Dependency correlation; declared shared failure units | V4-01 | [10.5281/zenodo.25082790](https://doi.org/10.5281/zenodo.25082790) |
| **v0.5.0** | Overlapping correlation: a dependency may belong to several shared failure units | V5-01 | [10.5281/zenodo.25087474](https://doi.org/10.5281/zenodo.25087474) |
| **v0.6.0** | Quantum resource exposure: a binary metric over comparable components | V6-01 | [10.5281/zenodo.25114780](https://doi.org/10.5281/zenodo.25114780) |
| **v0.7.0** | Temporal correlation: declared time-varying membership (`groups_at(t)`, `affected_at(t)`, `coverage_at(t)`, `change_points()`) | V7-01 | [10.5281/zenodo.25116899](https://doi.org/10.5281/zenodo.25116899) |
| **v0.8.0** | Migration scheduling: deterministic Serial SGS with priority ranking, dependencies and resources | V8-01 | [10.5281/zenodo.25122296](https://doi.org/10.5281/zenodo.25122296) |

## Two-axis framework

The framework is defined by two independent axes, extended with temporal and scheduling dimensions:

1. **Type A: mathematical assumption dependency.** Each component declares a `primary_family` (LAT, COD, HASH) and one or more `requirements` (kem, sig) with a primary algorithm and optional substitutes. It is measured by **HHI** (primary-family concentration) and **Impact** (family failure impact).

2. **Type B: implementation dependency.** Each component declares an `implementation` identifier. It is measured by **Exposure** and **ImplImpact** (v0.1.0: `whole_library` scope only).

The two axes are structurally independent: configurations with identical HHI can have arbitrary Type B concentration (D-003).

## Scope

**In scope**

- A two-axis framework (Type A + Type B) for cryptographic dependency.
- A taxonomy of 3 broad families, 6 operational algorithms and 6 function bindings.
- Twelve metrics: HHI, Impact, Exposure, ImplImpact, Impact_B+, Impact_min, Impact_max, Impact_corr, Quantum_Resource_Exposure, Coverage (quantum), Coverage(t) (temporal) and change_points.
- A Python package (`cryptodiversity` 0.8.0) with 571 tests.
- Twelve frozen experiments (D-001 to D-006, V3-05, V4-01, V5-01, V6-01, V7-01, V8-01) on 18 synthetic configurations.
- Six publication figures.

**Out of scope**

- Real institutional data.
- Subtype-level taxonomy (Module-LWE vs. NTRU, and so on).
- Scaling beyond N = 18.
- Production deployment.
- Dynamic budget over time.
- Graded margin / `excess_ratio`.

**Deferred beyond v0.1.0** (targeted at v0.2.0; see [`CHANGELOG.md`](CHANGELOG.md) for what shipped)

- Alternative implementation paths.
- Algorithm-to-module mapping.
- Build artifact scope.

## What is measured vs. what is claimed

**Measured across v0.1.0 to v0.8.0**

- Six frozen experiments: D-001, D-002, D-003, D-004, D-005, D-006.
- Two version experiments: V3-05 (uncertainty) and V4-01 (correlation).
- One overlap experiment: V5-01 (disjoint vs. overlapping).
- One quantum exposure experiment: V6-01 (four scenarios).
- One temporal experiment: V7-01 (four scenarios A/B/C/D).
- One scheduling experiment: V8-01 (four scenarios A/B/C/D).
- 18 synthetic configurations (10 baseline + 4 D-002 variants + 1 D-003 variant + 3 reused).
- 571 automated tests passing.

**Analytical (computed, not measured)**

- HHI, Impact, Exposure and ImplImpact per configuration.
- Per-component capability under each family.
- Type B distribution per implementation.
- `Impact_min`, `Impact_max`, `Impact_corr` and `Quantum_Resource_Exposure` bounds.
- `groups_at(t)`, `affected_at(t)`, `coverage_at(t)` and `change_points()` (v0.7.0).
- `migration_schedule`, `priority_ranking`, `start_time`, `end_time`, `resource_allocation` and `dependency_constraints` (v0.8.0).

**Not claimed**

- Real-world validation.
- That HHI should be abandoned.
- That the three families are independent in all mathematical senses.
- That Exposure and Impact are numerically independent in v0.1.0.
- That any configuration is "more secure".
- That overlapping groups imply statistical correlation or transitive failure.
- That quantum resource estimates imply breakability or a timeline.
- That `coverage_at(t) = 1.0` means "safe" or `coverage_at(t) = 0.0` means "unsafe".
- That change points are observed events (they are configuration changes).
- That a migration schedule is an actual migration (it is a plan).
- That priority equals scheduled order: dependencies and resources constrain execution.

## Key results

Across experiments on synthetic configurations, with **HHI** = family concentration and **Impact** = family failure consequence:

| Experiment | Focus | Key finding |
|---|---|---|
| D-001 | Baseline HHI/Impact on C1-C10 | C4 and C5: 2 algorithms in 1 family give the same HHI as 1 algorithm. Count ≠ diversity. |
| D-002 | Functional resilience (C6 variants) | HHI is constant (0.556); Impact(LAT) drops from 0.667 to 0.333 with one cross-family substitute. More substitutes from the same family change nothing. |
| D-003 | Type B isolation (C8, C9, C10, C9_var) | Type A is identical (HHI = 0.333). Type B varies from 0.333 (per build) to 1.000 (shared). |
| V3-05 | Dependency uncertainty | The full 0-to-1 uncertainty gap is reproduced inside the engine: `Impact_min = 0.0`, `Impact_max = 1.0`. |
| V4-01 | Dependency correlation | The independent model bounds single-failure impact at 0.5; the correlated model shows the true bound is 1.0. Hidden loss: **0.5**. |
| V5-01 | Overlapping correlation | `Impact_corr(provider-stack)` goes from 1/3 (disjoint) to 2/3 (overlapping). The union `Impact_corr(G)` stays 1.0. Gain: **1/3**. |
| V6-01 | Quantum resource exposure | Four scenarios: `not_evaluable` (no budget), 0.0 (exceeds budget), 1.0 (within budget), `not_evaluable` (no estimates). |
| V7-01 | Temporal correlation | `change_points` detect membership transitions and `Coverage(t)` varies dynamically. A: constant 0.666. B: 0.666 → 1.0 → 0.666. C: 0.666 → 0.333. D: 1.0 → 0.0. |
| V8-01 | Migration scheduling | A (no dependencies): parallel, makespan 3.0. B (chain): serial, makespan 3.0. C (resource bottleneck): serial, makespan 3.0. D (cycle): infeasible, E71. |

### D-002: HHI vs. Impact divergence

| Config | HHI | Impact(LAT) | C capable(LAT) |
|---|:-:|:-:|:-:|
| C6_0 | 0.556 | 0.667 | False |
| C6_1 | 0.556 | 0.333 | True |
| C6_2 | 0.556 | 0.333 | True |
| C6_3 | 0.556 | 0.333 | True |

**Observation:** adding a substitute from a different family (COD) reduces Impact from 2/3 to 1/3. Adding a second substitute from the same family (C6_3) does not change Impact. The substitute's family matters, not the count.

### D-003: Type A vs. Type B

| Config | HHI | Exposure per build | Structure |
|---|:-:|:-:|---|
| C8 | 0.333 | 0.333 | 3 independent builds |
| C9 | 0.333 | 1.000 | 1 shared build |
| C10 | 0.333 | 0.333 | 3 independent builds |
| C9_var | 0.333 | 0.667 + 0.333 | 1 shared + 1 independent |

**Observation:** Type A is identical across all four configurations while Type B varies from 1.0 to 1/3. Exposure equals Impact in v0.1.0 by construction (no alternative implementation paths are modelled).

### V3-05: dependency uncertainty gap

| Metric | Value |
|---|---|
| `Impact_min` | 0.0 |
| `Impact_max` | 1.0 |
| `incapable_min` | `[]` |
| `incapable_max` | `["A"]` |

**Observation:** the full 0-to-1 uncertainty gap is reproduced inside the engine. The gap is computable, not merely asserted.

### V4-01: independent vs. correlated

| Measurement | A (independent) | B (correlated) |
|---|---|---|
| Failure of `runtime-A` alone | 0.5 | n/a |
| Failure of `runtime-B` alone | 0.5 | n/a |
| Failure of the `shared-runtime` group | n/a | 1.0 |

**Observation:** a reader using only the independent model would bound single-failure impact at 0.5. The correlated model shows that the true bound is 1.0 for one shared failure event. The hidden loss is **0.5**, and it is computed, not asserted.

### V5-01: disjoint vs. overlapping

| Measurement | A (disjoint) | B (overlapping) |
|---|---|---|
| `Impact_corr(runtime-stack)` | 2/3 (A, B) | 2/3 (A, B) |
| `Impact_corr(provider-stack)` | **1/3 (C)** | **2/3 (B, C)** |
| `Impact_corr_max` | 2/3 | 2/3 |
| `Impact_corr(G)` | 1.0 (A, B, C) | 1.0 (A, B, C) |

**Observation:** overlap allows `provider-stack` to disable `runtime-B`, which disjoint groups cannot represent. The representational gain is **1/3** at the per-group level; the union is unchanged.

### V6-01: quantum resource exposure

| Scenario | Budget | `exposure` | `coverage` | Outcome |
|---|---|---|:-:|---|
| A | none | `not_evaluable` | 0.0 | `not_comparable` |
| B | 100 qubits | 0.0 | 1.0 | `exceeds_budget` |
| C | 3 dims | 1.0 | 1.0 | `within_budget` |
| D | 10000 qubits | `not_evaluable` | 0.0 | `not_comparable` |

**Observation:** `not_evaluable` is not `0.0`. `coverage` separates coverage from exposure. `exposure = 1.0` means "within budget", not "safe".

### V7-01: temporal correlation

| Scenario | `change_points` | `Coverage(t)` | Interpretation |
|---|---|---|---|
| A | `[0.0]` | 0.666 constant | One group, full horizon |
| B | `[0.0, 4.0, 6.0]` | 0.666 → 1.0 → 0.666 | Partial overlap, coverage peak |
| C | `[0.0, 5.0]` | 0.666 → 0.333 | Disjoint intervals, coverage drop |
| D | `[3.0, 8.0]` | 1.0 → 0.0 | Starts after `t_min`, coverage rise then fall |

**Observation:** `Coverage(t)` is dynamic and `change_points` identifies the critical times. `t_min` is a change point only when some group is active at `t_min`. Static correlation models cannot represent scenarios B, C or D.

### V8-01: migration scheduling

| Scenario | Constraint | `feasible` | `makespan` | Interpretation |
|---|---|:-:|:-:|---|
| A | No dependencies, no limits | True | 3.0 | Parallel (maximum duration) |
| B | Linear chain | True | 3.0 | Serial (sum) |
| C | Resource bottleneck | True | 3.0 | Serial (capacity = 1) |
| D | Cycle | False | 0.0 | E71 detected |

**Observation:** `makespan` alone does not distinguish A, B and C: all give 3.0, for different reasons. The per-task `start`/`end` times reveal the cause. Priority ≠ scheduled order: a high-priority component may be scheduled after a lower-priority one because of dependencies or resources.

### Summary

Seven structural dimensions of risk concentration are missed by counting algorithms: family composition (Type A), implementation distribution (Type B), failure correlation (v0.4.0), overlap in shared failure units (v0.5.0), quantum resource exposure (v0.6.0), temporal correlation (v0.7.0) and migration scheduling (v0.8.0). None is a substitute for the others.

## Mobile reports view

<p align="center">
  <a href="figures/site-desktop-v8.png">
    <img src="figures/site-preview-v8-opt.png" alt="CryptoDiversity v0.8.0: mobile view" width="320">
  </a>
</p>

<p align="center">
  <em>V8-01 migration scheduling: scenario matrix on mobile. Select the image to open the full desktop page.</em>
</p>

## Figures

All figures are stored in `figures/`.

### Figure 1: System model

<p align="center">
  <img src="figures/Figure_01_System_Model.png" alt="Figure 1: System model" width="900">
</p>

> **Figure 1.** The CryptoDiversity framework. A configuration maps to two independent axes: Type A (mathematical family concentration) and Type B (software implementation concentration). Each axis has its own metrics.

### Figure 2: HHI vs. Impact baseline (D-001)

<p align="center">
  <img src="figures/Figure_02_HHI_vs_Impact_Baseline.png" alt="Figure 2: HHI vs. Impact baseline" width="900">
</p>

> **Figure 2.** D-001: HHI vs. mean Impact on 10 configurations. C6 and C7 show divergence between HHI and Impact because of functional substitutes.

### Figure 3: Count vs. diversity

<p align="center">
  <img src="figures/Figure_03_Count_vs_Diversity.png" alt="Figure 3: Count vs. diversity" width="900">
</p>

> **Figure 3.** Count diversity vs. family diversity. Five algorithms from one family give the same HHI as one algorithm (left). Three algorithms from three families give a different HHI (right).

### Figure 4: HHI vs. Impact, C6 variants (D-002)

<p align="center">
  <img src="figures/Figure_04_HHI_vs_Impact_C6.png" alt="Figure 4: HHI vs. Impact on C6 variants" width="900">
</p>

> **Figure 4.** D-002: HHI stays constant (0.556) across C6_0 to C6_3 while Impact(LAT) changes from 0.667 to 0.333 with one cross-family substitute.

### Figure 5: Type A vs. Type B (D-003)

<p align="center">
  <img src="figures/Figure_05_Type_A_vs_Type_B.png" alt="Figure 5: Type A vs. Type B" width="900">
</p>

> **Figure 5.** D-003: Type A is identical across four configurations (HHI = 0.333) while Type B varies from 0.333 (per build) to 1.000 (shared build).

### Figure 6: Implementation exposure (D-003)

<p align="center">
  <img src="figures/Figure_06_Implementation_Exposure.png" alt="Figure 6: Implementation exposure" width="900">
</p>

> **Figure 6.** C9 (single shared build, exposure = 1.0) vs. C10 (three independent builds, exposure = 0.333 each). Same Type A metrics, different Type B concentration.

## Methodological choices

**Taxonomy**

| Parameter | Value |
|---|---|
| Families | LAT, COD, HASH |
| Algorithms | ML-KEM, ML-DSA, FN-DSA, HQC, Classic McEliece, SLH-DSA |
| Functions | kem, sig |
| Subtypes | Documented, not separated in metrics |

**Evaluation protocol**

| Step | Method |
|---|---|
| Comparison | Exact (deterministic) |
| Metrics | HHI, Impact, Exposure, ImplImpact, Impact_min, Impact_max, Impact_corr, Quantum_Resource_Exposure, Coverage(t), change_points, migration_schedule |
| Failure model | Family failure is a modelled scenario, not a claim |
| Temporal model | Declared intervals, deterministic (v0.7.0) |
| Scheduling model | Deterministic Serial SGS (v0.8.0) |
| Scope (Type B) | `whole_library` only in v0.1.0 |
| Reproducibility | JSON records, 571 tests |

## Experimental programme

| Experiment | Focus | Sample | Status |
|:-:|---|---|:-:|
| **D-001** | Baseline HHI/Impact on C1-C10 | 10 configs | ✅ Executed, CLOSED |
| **D-002** | Functional resilience (C6 variants: C6_0 to C6_3) | 4 configs | ✅ Executed, CLOSED |
| **D-003** | Type B isolation (C8, C9, C10, C9_var) | 4 configs | ✅ Executed, CLOSED |
| **D-004** | Alternative implementation paths | 3 configs | ✅ Executed, CLOSED (v0.2.0) |
| **D-005** | Total implementation failure | 3 configs | ✅ Executed, CLOSED (v0.2.0) |
| **D-006** | Shared dependency failure | 3 configs | ✅ Executed, CLOSED (v0.2.0) |
| **V3-05** | Full 0-to-1 uncertainty gap | 1 config | ✅ Executed (v0.3.0) |
| **V4-01** | Independent vs. correlated | 2 configs | ✅ Executed (v0.4.0) |
| **V5-01** | Disjoint vs. overlapping | 2 configs | ✅ Executed (v0.5.0) |
| **V6-01** | Quantum resource exposure | 4 configs | ✅ Executed (v0.6.0) |
| **V7-01** | Temporal correlation | 4 configs | ✅ Executed (v0.7.0) |
| **V8-01** | Migration scheduling | 4 configs | ✅ Executed (v0.8.0) |

The experimental series D-001 to D-006 is **closed**, and D-001 to D-003 are not reopened. For per-experiment scope, results, frozen files and generalization limits, see [`reports/README.md`](reports/README.md). The open questions listed there are independent research opportunities, not commitments.

**Reproducibility snapshot**

| Check | Result |
|---|---|
| Test suite | `571 / 571 passed` |
| Figure scripts | Deterministic (JSON records) |
| Paper PDF | Generated from Markdown |
| DOI | `10.5281/zenodo.25122296` |

---

## Installation

Requires Python 3.10+.

**From PyPI**

```bash
pip install cryptodiversity
```

**From source (development)**

```bash
git clone https://github.com/gitdeeper16/CryptoDiversity.git
cd CryptoDiversity
pip install -e ".[dev]"
```

## Quickstart

Run the examples from the repository root so that the relative fixture paths resolve.

**Baseline analysis (v0.1.0)**

```python
from cryptodiversity.config import load_config
from cryptodiversity.validate import validate_config
from cryptodiversity.report import analyze

cfg = load_config("tests/fixtures/configs/C6.json")
errs = validate_config(cfg)
if not errs:
    report = analyze(cfg)
    print(f"HHI = {report.hhi:.4f}")
    print(f"Impact(LAT) = {report.family_impact['LAT'].impact:.4f}")
```

**Dependency-aware analysis (v0.2.0-beta and later)**

```python
from cryptodiversity.config import Scenario, load_config
from cryptodiversity.report import analyze

cfg = load_config("tests/fixtures/configs/v0.2.0-beta/deps_valid.json")
scenario = Scenario(failed_dependencies=["libfoo"])
report = analyze(cfg, scenario=scenario)
print(f"Impact_B+ = {report.scenario_impact.impact:.4f}")
```

**Uncertainty bounds (v0.3.0)**

```python
from cryptodiversity.config import Scenario, load_config
from cryptodiversity.report import analyze

cfg = load_config("tests/fixtures/configs/v0.3.0/uncertainty_valid.json")
scenario = Scenario(failed_dependencies=["runtime-A"])
report = analyze(cfg, scenario=scenario, with_bounds=True)
print(f"Impact_min = {report.uncertainty_bounds.impact_min:.4f}")
print(f"Impact_max = {report.uncertainty_bounds.impact_max:.4f}")
```

**Correlation analysis (v0.4.0)**

```python
from cryptodiversity.config import load_config
from cryptodiversity.report import analyze

cfg = load_config("tests/fixtures/configs/v0.4.0/v401_B.json")
report = analyze(cfg, with_correlation=True)
print(f"Impact_corr_max = {report.correlation.max_impact:.4f}")
print(f"Impact_corr(G) = {report.correlation.combined_impact:.4f}")
```

**Overlapping correlation (v0.5.0)**

```python
from cryptodiversity.config import load_config
from cryptodiversity.report import analyze

cfg = load_config("tests/fixtures/configs/v0.4.0/v501_overlap.json")
report = analyze(cfg, with_correlation=True)
for g in report.correlation.per_group:
    print(f"{g.group}: {g.impact:.4f}, {g.incapable_components}")
print(f"max: {report.correlation.max_impact:.4f}")
print(f"combined: {report.correlation.combined_impact:.4f}")
```

**Quantum resource exposure (v0.6.0)**

```python
from cryptodiversity.config import load_config
from cryptodiversity.report import analyze

cfg = load_config("tests/fixtures/configs/v0.6.0/qr_valid.json")
cfg.quantum_budget = {"logical_qubits": 2000, "t_depth": 10000}
report = analyze(cfg, with_quantum_exposure=True)
print(f"exposure: {report.quantum_exposure.exposure}")
print(f"coverage: {report.quantum_exposure.coverage}")
```

**Temporal correlation (v0.7.0)**

```python
from cryptodiversity.config import load_config
from cryptodiversity.report import analyze

cfg = load_config("tests/fixtures/configs/v0.7.0/temporal_valid.json")
report = analyze(cfg, with_temporal=True)
for cp in report.temporal.coverage_at_points:
    print(f"t={cp.t}: coverage={cp.coverage}, groups={cp.active_groups}")
```

**Migration scheduling (v0.8.0)**

```python
from cryptodiversity.config import load_config
from cryptodiversity.report import analyze

cfg = load_config("tests/fixtures/configs/v0.8.0/schedule_valid.json")
report = analyze(cfg, with_schedule=True)
print(f"feasible: {report.migration_schedule.feasible}")
print(f"makespan: {report.migration_schedule.makespan}")
for task in report.migration_schedule.tasks:
    print(f"{task.component_id}: {task.start_time}-{task.end_time}")
```

**Reproduce the experiments**

```bash
PYTHONPATH=src python3 scripts/run_d001_baseline.py
PYTHONPATH=src python3 scripts/run_d002_resilience.py
PYTHONPATH=src python3 scripts/run_d003_type_b.py
PYTHONPATH=src python3 scripts/run_v3_full_gap.py
PYTHONPATH=src python3 scripts/run_v4_01.py
PYTHONPATH=src python3 scripts/run_v5_01.py
PYTHONPATH=src python3 scripts/run_v6_01.py
PYTHONPATH=src python3 scripts/run_v7_01.py
PYTHONPATH=src python3 scripts/run_v8_01.py
```

## Repository structure

```text
CryptoDiversity/
├── README.md
├── CHANGELOG.md
├── CITATION.cff
├── LICENSE
├── AUTHORS.md
├── CONTRIBUTING.md
├── INSTALL.md
├── SECURITY.md
├── DEPLOY.md
├── INVENTORY.md
├── pyproject.toml
├── docker-compose.yml
├── .gitlab-ci.yml
├── .readthedocs.yaml
├── .pre-commit-config.yaml
│
├── docs/
│   ├── crypto_taxonomy.md
│   ├── tool_spec.md
│   ├── paper_cryptodiversity.md
│   ├── AsPredicted #330842.pdf
│   ├── v0.2.0/
│   ├── v0.3.0/
│   ├── v0.4.0/
│   ├── v0.5.0/
│   ├── v0.6.0/
│   ├── v0.7.0/
│   └── v0.8.0/
│       ├── migration_scheduling_spec.md
│       ├── paper_v0.8.0.md
│       └── paper_v0.8.0.pdf
│
├── figures/
│
├── reports/
│   ├── README.md
│   ├── d001_frozen.md + d001_baseline.json + d001_summary.json
│   ├── d002_frozen.md + d002_baseline.json + d002_summary.json
│   ├── d003_frozen.md + d003_baseline.json + d003_summary.json
│   ├── d004_frozen.md + d004_summary.json
│   ├── d005_frozen.md + d005_summary.json
│   ├── d006_frozen.md + d006_summary.json
│   ├── beta05_summary.json
│   ├── v3_full_gap.json
│   ├── v4_01_A.json + v4_01_B.json + v4_01_summary.json
│   ├── v5_01_disjoint.json + v5_01_overlap.json + v5_01_summary.json
│   ├── v6_01_*.json + v6_01_summary.json
│   ├── v7_01_A.json + v7_01_B.json + v7_01_C.json + v7_01_D.json + v7_01_summary.json
│   └── v8_01_A.json + v8_01_B.json + v8_01_C.json + v8_01_D.json + v8_01_summary.json
│
├── src/cryptodiversity/
│   ├── __init__.py
│   ├── taxonomy.py
│   ├── config.py
│   ├── validate.py
│   ├── temporal.py
│   ├── scheduling.py
│   ├── metrics.py
│   ├── report.py
│   └── cli.py
│
├── scripts/
│   ├── run_d001_baseline.py
│   ├── ...
│   ├── run_v6_01.py
│   ├── run_v7_01.py
│   └── run_v8_01.py
│
└── tests/
    ├── fixtures/configs/v0.6.0/
    ├── fixtures/configs/v0.7.0/
    ├── fixtures/configs/v0.8.0/
    ├── test_ground_truth.py
    ├── ...
    ├── test_cli_quantum.py
    ├── test_cli_temporal.py
    └── test_cli_scheduling.py
```

## Testing and verification

| Element | Status |
|---|:-:|
| Taxonomy (3 families, 6 algorithms, 6 bindings) | ✅ Complete |
| Config model + structural validation | ✅ Complete |
| Semantic validation (E01 to E74) | ✅ Complete |
| HHI (Type A concentration) | ✅ Complete |
| Impact (Type A consequence) | ✅ Complete |
| Exposure (Type B concentration) | ✅ Complete |
| ImplImpact (Type B consequence) | ✅ Complete |
| Impact_B+ (dependency-aware, v0.2.0-beta) | ✅ Complete |
| Impact_min / Impact_max (uncertainty, v0.3.0) | ✅ Complete |
| Impact_corr (correlation, v0.4.0) | ✅ Complete |
| Impact_corr with overlap (v0.5.0) | ✅ Complete |
| Quantum_Resource_Exposure (v0.6.0) | ✅ Complete |
| groups_at / affected_at / coverage_at / change_points (v0.7.0) | ✅ Complete |
| migration_schedule / priority_ranking / start_time / end_time (v0.8.0) | ✅ Complete |
| CLI (`validate`, `analyze`, `analyze-dir`, `--scenario`, `--with-bounds`, `--with-correlation`, `--with-quantum-exposure`, `--with-temporal`, `--with-schedule`) | ✅ Complete |
| D-001 to D-006 | ✅ Executed (CLOSED) |
| V3-05, V4-01, V5-01, V6-01, V7-01, V8-01 | ✅ Executed |
| Automated tests | ✅ 571 / 571 passed |
| Figures 1 to 6 | ✅ Generated |
| Paper (Markdown + PDF) | ✅ Written (v0.1.0 to v0.8.0) |
| Pre-registration (AsPredicted #330842) | ✅ Published |
| DOI | ✅ 10.5281/zenodo.25122296 |

```bash
PYTHONPATH=src pytest tests/ -q
# 571 passed
```

## What this repository does not claim

- ✖ That real-world validation has been done.
- ✖ That HHI should be abandoned.
- ✖ That the three families are independent in all mathematical senses.
- ✖ That Exposure and Impact are numerically independent in v0.1.0 (they are equal by construction).
- ✖ That any specific configuration is "more secure".
- ✖ That the model captures all forms of risk concentration.
- ✖ That overlapping groups imply statistical correlation, transitive failure or co-failure probability.
- ✖ That quantum resource estimates imply breakability, a timeline or a probability.
- ✖ That `exposure = 1.0` means "safe" or `exposure = 0.0` means "unsafe".
- ✖ That `coverage_at(t) = 1.0` means "safe" or `coverage_at(t) = 0.0` means "unsafe".
- ✖ That change points are observed events (they are configuration changes).
- ✖ That a migration schedule is an actual migration (it is a plan).
- ✖ That priority equals scheduled order.
- ✖ A CRQC date forecast.
- ✖ Production deployment or operational readiness.
- ✖ A general-purpose cryptographic inventory tool.

## Threats to validity

| # | Threat | Description |
|:-:|---|---|
| T1 | Synthetic configurations | 18 in total, designed to isolate specific properties. |
| T2 | Broad-family taxonomy only | Subtypes (Module-LWE vs. NTRU) are documented but not separated. |
| T3 | Exposure = Impact in v0.1.0 | By modelling assumption (no alternative implementation paths). |
| T4 | Whole-library scope | Type B is measured at whole-library granularity only. |
| T5 | No real deployment data | All configurations are synthetic. |
| T6 | Single tool implementation | `cryptodiversity` 0.8.0 only. |
| T7 | No correlation discovery | Correlation groups are declared, not discovered. |
| T8 | No statistical correlation | `correlation_groups` encodes a declared shared failure unit; no probability or coefficient is estimated. |
| T9 | No transitive closure | Failure of a group affects only its members. Sharing a member does not propagate failure between groups. |
| T10 | No hardware timeline | Resource estimates are published figures, not predictions of hardware availability. |
| T11 | No probability | The model is deterministic; no probability of a quantum computer or of an attack is estimated. |
| T12 | Declared temporal intervals | Temporal membership is declared, not inferred. No continuous-time stochastic process is modelled. |
| T13 | Declared scheduling inputs | Durations, demands and dependencies are declared, not inferred. No actual migration is simulated. |
| T14 | Single scheduling algorithm | Serial SGS only. Parallel SGS and other RCPSP algorithms are not implemented. |

## Related work

| Area | References | Role |
|---|---|---|
| Post-quantum standards | NIST FIPS 203, 204, 205 | Algorithm definitions |
| Code-based fallback | NIST HQC selection (2025) | Diversity argument |
| Threat framing | Mosca (2018); NIST IR 8547 | Motivation |
| PQC deployment | ETSI TR 104 016 | Standards context |
| Risk concentration | Herfindahl-Hirschman Index | HHI metric |
| Quantum resource estimation | Gidney & Ekerå (2021); Häner et al. (2020) | Resource vector sources |
| Scheduling theory | Kolisch (1996); Herroelen & Leus (2005) | SGS algorithm |
| Software design diversity | Avizienis & Chen (1977); Knight & Leveson (1986); Littlewood, Popov & Strigini (2001) | Independence assumption critique |

## Citation

Machine-readable metadata is in [`CITATION.cff`](CITATION.cff).

**APA**

> Baladi, S. (2026). *CryptoDiversity: Cryptographic Assumption Concentration and Dependency Risk Analysis* (Version 0.8.0). Zenodo. https://doi.org/10.5281/zenodo.25122296

To cite all versions, use the concept DOI: <https://doi.org/10.5281/zenodo.25034664>

<details>
<summary><b>BibTeX (paper)</b></summary>

```bibtex
@misc{baladi2026cryptodiversity,
  author    = {Baladi, Samir},
  title     = {CryptoDiversity: Cryptographic Assumption Concentration and Dependency Risk Analysis},
  year      = {2026},
  version   = {0.8.0},
  publisher = {Zenodo},
  doi       = {10.5281/zenodo.25122296},
  url       = {https://doi.org/10.5281/zenodo.25122296}
}
```

</details>

**Related identifiers**

| Resource | Identifier | Type |
|---|---|:-:|
| Zenodo (all versions) | [10.5281/zenodo.25034664](https://doi.org/10.5281/zenodo.25034664) | DOI |
| Zenodo (v0.8.0) | [10.5281/zenodo.25122296](https://doi.org/10.5281/zenodo.25122296) | DOI |
| Zenodo (v0.7.0) | [10.5281/zenodo.25116899](https://doi.org/10.5281/zenodo.25116899) | DOI |
| Zenodo (v0.6.0) | [10.5281/zenodo.25114780](https://doi.org/10.5281/zenodo.25114780) | DOI |
| Zenodo (v0.5.0) | [10.5281/zenodo.25087474](https://doi.org/10.5281/zenodo.25087474) | DOI |
| Zenodo (v0.4.0) | [10.5281/zenodo.25082790](https://doi.org/10.5281/zenodo.25082790) | DOI |
| Zenodo (v0.3.0) | [10.5281/zenodo.25081572](https://doi.org/10.5281/zenodo.25081572) | DOI |
| Zenodo (v0.2.0-beta) | [10.5281/zenodo.25080175](https://doi.org/10.5281/zenodo.25080175) | DOI |
| Zenodo (v0.1.0) | [10.5281/zenodo.25034665](https://doi.org/10.5281/zenodo.25034665) | DOI |
| Figshare | [10.6084/m9.figshare.35273260](https://doi.org/10.6084/m9.figshare.35273260) | DOI |
| OSF | [10.17605/OSF.IO/PJ7XE](https://doi.org/10.17605/OSF.IO/PJ7XE) | DOI |
| AsPredicted #330842 | [aspredicted.org/vp7qa4.pdf](https://aspredicted.org/vp7qa4.pdf) | Pre-registration |
| PyPI | [cryptodiversity](https://pypi.org/project/cryptodiversity/) | Package |
| Website | [gitdeeper16.github.io/CryptoDiversity](https://gitdeeper16.github.io/CryptoDiversity/) | Website |
| ORCID | [0009-0003-8903-0029](https://orcid.org/0009-0003-8903-0029) | ORCID |

## Author

**Samir Baladi**, Principal Investigator and Lead Developer, Ronin Institute / Rite of Renaissance

| | |
|---|---|
| Email | gitdeeper@gmail.com |
| ORCID | [0009-0003-8903-0029](https://orcid.org/0009-0003-8903-0029) |
| Zenodo | [10.5281/zenodo.25122296](https://doi.org/10.5281/zenodo.25122296) |
| Figshare | [10.6084/m9.figshare.35273260](https://doi.org/10.6084/m9.figshare.35273260) |
| OSF | [10.17605/OSF.IO/PJ7XE](https://doi.org/10.17605/OSF.IO/PJ7XE) |
| PyPI | [cryptodiversity](https://pypi.org/project/cryptodiversity/) |
| AsPredicted | [#330842](https://aspredicted.org/vp7qa4.pdf) |
| Mirrors | [GitHub](https://github.com/gitdeeper16/CryptoDiversity) · [GitLab](https://gitlab.com/gitdeeper16/CryptoDiversity) · [Gitea](https://gitea.com/gitdeeper16/CryptoDiversity) · [Codeberg](https://codeberg.org/gitdeeper16/CryptoDiversity) · [Bitbucket](https://bitbucket.org/gitdeeper16/CryptoDiversity) |

## Pre-registration

This study is registered on AsPredicted:

- **AsPredicted #330842:** <https://aspredicted.org/vp7qa4.pdf>
- **Date:** 2026-12-09
- **Status:** anonymous (for blind peer review)
- **Local copy:** [`docs/AsPredicted #330842.pdf`](docs/AsPredicted%20%23330842.pdf)

The pre-registration covers D-001 (baseline HHI/Impact), D-002 (functional resilience) and D-003 (Type B isolation). It does not cover the experiments added later (D-004 onward and the V-series).

## License

Documentation and papers: **CC BY 4.0**. Code: **MIT** (see [LICENSE](LICENSE)).

---

## Final Release Notice

**CryptoDiversity v0.8.0 is the final release of the v0.x series.**

The research programme that began with v0.1.0 (D-001) has reached its planned conclusion:

- **v0.1.0:** baseline measurement (HHI, Impact, Exposure, ImplImpact).
- **v0.2.0:** path-aware resilience and dependency-aware analysis.
- **v0.3.0:** dependency uncertainty bounds.
- **v0.4.0:** dependency correlation.
- **v0.5.0:** overlapping correlation.
- **v0.6.0:** quantum resource exposure.
- **v0.7.0:** temporal correlation.
- **v0.8.0:** migration scheduling.

All planned experiments (D-001 to D-006, V3-05, V4-01, V5-01, V6-01, V7-01, V8-01) are executed and frozen. All specifications are written, all papers are published, and the test suite (571 tests, 86% coverage) is complete.

What remains open, listed in [`reports/README.md`](reports/README.md) and in each paper's "Open questions" section, consists of independent research opportunities, not commitments:

- Real institutional data.
- Dependency discovery (automatic, not declared).
- Probabilities on possible dependencies.
- Partial implementation failure modelling.
- Dynamic budget over time.
- Graded margin / `excess_ratio`.
- Multi-resource parallelism.
- Deadline-constrained scheduling.
- Scaling beyond N = 18.

These are offered to the research community as starting points, not as promises of future releases.

The v0.x series is complete and **no v0.9.0 is planned**. Any future work would be a new series (v1.x), with a new pre-registration, a new research question and a new scope. The current record stands as published.

---

<div align="center">

**CryptoDiversity v0.8.0: Final Release**

Cryptographic Assumption Concentration and Dependency Risk Analysis

© 2026 Samir Baladi · Ronin Institute / Rite of Renaissance

DOI: 10.5281/zenodo.25122296 (v0.8.0) · All versions: 10.5281/zenodo.25034664 · Figshare: 10.6084/m9.figshare.35273260 · OSF: 10.17605/OSF.IO/PJ7XE · PyPI: cryptodiversity · AsPredicted #330842 · ORCID: 0009-0003-8903-0029

*The v0.x series is complete.*

</div>
