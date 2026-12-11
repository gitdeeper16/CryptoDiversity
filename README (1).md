<div align="center">

# CryptoDiversity

### Cryptographic Assumption Concentration and Dependency Risk Analysis

*Beyond Algorithm Counting: measuring what algorithm counts miss*

[![Version](https://img.shields.io/badge/Version-0.3.0-orange)](CHANGELOG.md)
[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://python.org)
[![Zenodo DOI (v0.3.0)](https://img.shields.io/badge/Zenodo%20v0.3.0-10.5281%2Fzenodo.25081572-orange)](https://doi.org/10.5281/zenodo.25081572)
[![Zenodo DOI (v0.1.0)](https://img.shields.io/badge/Zenodo%20v0.1.0-10.5281%2Fzenodo.25034665-blue)](https://doi.org/10.5281/zenodo.25034665)
[![Zenodo DOI (v0.2.0-beta)](https://img.shields.io/badge/Zenodo%20v0.2.0--beta-10.5281%2Fzenodo.25080175-orange)](https://doi.org/10.5281/zenodo.25080175)
[![Figshare DOI](https://img.shields.io/badge/Figshare-10.6084%2Fm9.figshare.35273260-blue)](https://doi.org/10.6084/m9.figshare.35273260)
[![OSF](https://img.shields.io/badge/OSF-10.17605%2FOSF.IO%2FPJ7XE-purple)](https://doi.org/10.17605/OSF.IO/PJ7XE)
[![PyPI](https://img.shields.io/badge/PyPI-cryptodiversity-blue?logo=pypi&logoColor=white)](https://pypi.org/project/cryptodiversity/)
[![AsPredicted](https://img.shields.io/badge/AsPredicted-330842-blue)](https://aspredicted.org/vp7qa4.pdf)
[![Tests](https://img.shields.io/badge/tests-388%20passed-brightgreen)](#testing-and-verification)
[![License: CC BY 4.0](https://img.shields.io/badge/Docs-CC%20BY%204.0-lightgrey)](https://creativecommons.org/licenses/by/4.0/)
[![License: MIT](https://img.shields.io/badge/Code-MIT-yellow.svg)](LICENSE)
[![ORCID](https://img.shields.io/badge/ORCID-0009--0003--8903--0029-a6ce39?logo=orcid&logoColor=white)](https://orcid.org/0009-0003-8903-0029)
[![Status](https://img.shields.io/badge/Status-v0.3.0%20current-brightgreen)](CHANGELOG.md)

[Paper v0.3.0 (PDF)](docs/v0.3.0/paper_v0.3.0.pdf) · [Paper v0.3.0 (Markdown)](docs/v0.3.0/paper_v0.3.0.md) · [Paper v0.2.0-beta (PDF)](docs/v0.2.0/paper_v0.2.0-beta.pdf) · [Paper v0.2.0-beta (Markdown)](docs/v0.2.0/paper_v0.2.0-beta.md) · [Paper v0.2.0-alpha (PDF)](docs/v0.2.0/paper_v0.2.0.pdf) · [Paper v0.2.0-alpha (Markdown)](docs/v0.2.0/paper_v0.2.0.md) · [Paper v0.1.0 (PDF)](docs/paper_cryptodiversity_v0.1.0.pdf) · [Zenodo v0.3.0](https://doi.org/10.5281/zenodo.25081572) · [Zenodo v0.2.0-beta](https://doi.org/10.5281/zenodo.25080175) · [Zenodo v0.1.0](https://doi.org/10.5281/zenodo.25034665) · [Zenodo (all versions)](https://doi.org/10.5281/zenodo.25034664) · [Figshare](https://doi.org/10.6084/m9.figshare.35273260) · [OSF](https://doi.org/10.17605/OSF.IO/PJ7XE) · [PyPI](https://pypi.org/project/cryptodiversity/) · [GitHub](https://github.com/gitdeeper16/CryptoDiversity) · [GitLab](https://gitlab.com/gitdeeper16/CryptoDiversity) · [Gitea](https://gitea.com/gitdeeper16/CryptoDiversity) · [Codeberg](https://codeberg.org/gitdeeper16/CryptoDiversity) · [Bitbucket](https://bitbucket.org/gitdeeper16/CryptoDiversity)

</div>

---

> [!IMPORTANT]
> **Status (v0.3.0, current):** v0.3.0 introduces **Dependency Uncertainty** — bounded `Impact_min` / `Impact_max` metrics and the **V3-05** experiment reproducing the full 0-to-1 uncertainty gap. **388 automated tests passing** (91% coverage).
>
> **What exists (cumulative):**
> - **v0.1.0:** D-001 (baseline HHI/Impact), D-002 (functional resilience), D-003 (Type B implementation concentration).
> - **v0.2.0-alpha:** D-004 (alternative implementation paths).
> - **v0.2.0-beta:** Dependency-aware resilience, D-005 (total implementation failure), D-006 (shared dependencies), BETA-05.
> - **v0.3.0:** Dependency uncertainty bounds (`Impact_min`/`Impact_max`), V3-05 (full 0-to-1 gap). Declared vs possible dependencies.
> See [reports/README.md](reports/README.md) for scope, results, and limits.
>
> **What does not exist yet:** real institutional data, dependency *discovery* (only declared/possible lists), probabilities on possible dependencies, partial implementation failure, dynamic dependency changes, security independence proofs, composite security score, and scaling beyond 18 synthetic configurations. These are open research opportunities, not commitments.
>
> **Scope:** All conclusions apply to the 18 synthetic configurations. They do not generalize beyond their stated scenarios.

## Contents

- [Overview](#overview)
- [Central question](#central-question)
- [Two-axis framework](#two-axis-framework)
- [Scope](#scope)
- [What is measured vs. what is claimed](#what-is-measured-vs-what-is-claimed)
- [Key results](#key-results)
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
- [Experiments — status snapshot](#experiments--status-snapshot)
- [License](#license)

---

## Overview

**CryptoDiversity** studies how cryptographic diversity is measured during the **post-quantum migration of PKI-related data**, under joint temporal and operational uncertainty. It provides a research framework for answering one precise question:

> Does counting deployed algorithms, or measuring family concentration alone, capture the level of diversity and resilience in cryptographic configurations?

The framework separates two independent axes:

- **Type A:** mathematical assumption family (LAT, COD, HASH).
- **Type B:** software implementation (builds, libraries, artifacts).

It provides a taxonomy, a validation layer (17 error codes), four metrics (HHI, Impact, Exposure, ImplImpact), a Python package, and three frozen experiments.

## Central question

> Under joint temporal and operational uncertainty, does counting deployed algorithms or measuring family concentration alone capture the level of diversity and resilience in cryptographic configurations?

**Core contribution:** *Two-Axis Cryptographic Dependency Measurement.*

- A migration method asks: *which algorithm should we deploy?*
- **CryptoDiversity** asks: *does deploying multiple algorithms actually reduce risk concentration?*

## Two-axis framework

The framework is defined by two independent axes and four metrics:

1. **Type A — Mathematical Assumption Dependency.** Each component declares a `primary_family` (LAT, COD, HASH) and one or more `requirements` (kem, sig) with a primary algorithm and optional substitutes. Measured by **HHI** (Primary-Family Concentration) and **Impact** (Family Failure Impact).

2. **Type B — Implementation Dependency.** Each component declares an `implementation` identifier. Measured by **Exposure** and **ImplImpact** (v0.1.0: `whole_library` scope only).

The two axes are structurally independent. Configurations with identical HHI can have arbitrary Type B concentration (D-003).

## Scope

**In scope**

- A two-axis framework (Type A + Type B) for cryptographic dependency.
- A taxonomy of 3 broad families, 6 operational algorithms, 6 function bindings.
- Four metrics (HHI, Impact, Exposure, ImplImpact).
- A Python package (`cryptodiversity` 0.1.0) with 388 tests.
- Three frozen experiments (D-001, D-002, D-003) on 18 synthetic configurations.
- Six publication figures.

**Out of scope**

- Real institutional data.
- Alternative implementation paths (v0.2.0).
- Algorithm-to-module mapping (v0.2.0).
- Build artifact scope (v0.2.0).
- Subtype-level taxonomy (Module-LWE vs NTRU, etc.).
- Scaling beyond N=18.
- Production deployment.

## What is measured vs. what is claimed

**Measured in v0.1.0**

- Three experiments: D-001, D-002, D-003.
- 18 synthetic configurations (10 baseline + 4 D-002 variants + 1 D-003 variant + 3 reused).
- 388 automated tests passing.

**Analytical (computed, not measured)**

- HHI, Impact, Exposure, ImplImpact per configuration.
- Per-component capability under each family.
- Type B distribution per implementation.

**Not claimed**

- Real-world validation.
- That HHI should be abandoned.
- That the three families are independent in all mathematical senses.
- That Exposure and Impact are numerically independent in v0.1.0.
- That any configuration is "more secure".

## Key results

Across three experiments on synthetic configurations, with **HHI** = family concentration and **Impact** = family failure consequence:

| Experiment | Focus | Key finding |
|---|---|---|
| D-001 | Baseline HHI/Impact on C1-C10 | C4 and C5: 2 algorithms, 1 family -> same HHI as 1 algorithm. Count != diversity. |
| D-002 | Functional resilience (C6 variants) | HHI constant (0.556), Impact(LAT) drops 0.667 -> 0.333 with one cross-family substitute. More substitutes from same family: no change. |
| D-003 | Type B isolation (C8, C9, C10, C9_var) | Type A identical (HHI=0.333). Type B varies from 0.333 (per build) to 1.000 (shared). |

### D-002: HHI vs Impact divergence

| Config | HHI | Impact(LAT) | C capable(LAT) |
|---|:-:|:-:|:-:|
| C6_0 | 0.556 | 0.667 | False |
| C6_1 | 0.556 | 0.333 | True |
| C6_2 | 0.556 | 0.333 | True |
| C6_3 | 0.556 | 0.333 | True |

**Observation:** Adding a substitute from a different family (COD) reduces Impact from 2/3 to 1/3. Adding a second substitute from the same family (C6_3) does not change Impact. Substitute family matters, not count.

### D-003: Type A vs Type B

| Config | HHI | Exposure per build | Structure |
|---|:-:|:-:|---|
| C8 | 0.333 | 0.333 | 3 independent builds |
| C9 | 0.333 | 1.000 | 1 shared build |
| C10 | 0.333 | 0.333 | 3 independent builds |
| C9_var | 0.333 | 0.667 + 0.333 | 1 shared + 1 independent |

**Observation:** Type A is identical across all four. Type B varies from 1.0 to 1/3. Exposure == Impact in v0.1.0 by construction (no alternative implementation paths modeled).

### Summary

Two independent structural dimensions of risk concentration are missed by counting algorithms: family composition (Type A) and implementation distribution (Type B). Neither is a substitute for the other.

## Figures

All figures are stored in `figures/`.

### Figure 1: System model

<p align="center">
  <img src="figures/Figure_01_System_Model.png" alt="Figure 1: System model" width="900">
</p>

> **Figure 1.** The CryptoDiversity framework. A configuration maps to two independent axes: Type A (mathematical family concentration) and Type B (software implementation concentration). Each axis has its own metrics.

### Figure 2: HHI vs Impact baseline (D-001)

<p align="center">
  <img src="figures/Figure_02_HHI_vs_Impact_Baseline.png" alt="Figure 2: HHI vs Impact baseline" width="900">
</p>

> **Figure 2.** D-001: HHI vs mean Impact on 10 configurations. C6 and C7 show divergence between HHI and Impact due to functional substitutes.

### Figure 3: Count vs diversity

<p align="center">
  <img src="figures/Figure_03_Count_vs_Diversity.png" alt="Figure 3: Count vs diversity" width="900">
</p>

> **Figure 3.** Count diversity vs family diversity. Five algorithms from one family give the same HHI as one algorithm (left). Three algorithms from three families give a different HHI (right).

### Figure 4: HHI vs Impact, C6 variants (D-002)

<p align="center">
  <img src="figures/Figure_04_HHI_vs_Impact_C6.png" alt="Figure 4: HHI vs Impact on C6 variants" width="900">
</p>

> **Figure 4.** D-002: HHI remains constant (0.556) across C6_0..C6_3 while Impact(LAT) changes from 0.667 to 0.333 with one cross-family substitute.

### Figure 5: Type A vs Type B (D-003)

<p align="center">
  <img src="figures/Figure_05_Type_A_vs_Type_B.png" alt="Figure 5: Type A vs Type B" width="900">
</p>

> **Figure 5.** D-003: Type A is identical across four configurations (HHI = 0.333) while Type B varies from 0.333 (per build) to 1.000 (shared build).

### Figure 6: Implementation exposure (D-003)

<p align="center">
  <img src="figures/Figure_06_Implementation_Exposure.png" alt="Figure 6: Implementation exposure" width="900">
</p>

> **Figure 6.** C9 (single shared build, exposure = 1.0) vs C10 (three independent builds, exposure = 0.333 each). Same Type A metrics, different Type B concentration.

## Methodological choices

**Taxonomy**

| Parameter | Value |
|---|---|
| Families | LAT, COD, HASH |
| Algorithms | ML-KEM, ML-DSA, FN-DSA, HQC, Classic McEliece, SLH-DSA |
| Functions | kem, sig |
| Subtypes | documented, not separated in metrics |

**Evaluation protocol**

| Step | Method |
|---|---|
| Comparison | Exact (deterministic) |
| Metrics | HHI, Impact, Exposure, ImplImpact |
| Failure model | Family failure = modeled scenario, not a claim |
| Scope (Type B) | `whole_library` only in v0.1.0 |
| Reproducibility | JSON records, 388 tests |

## Experimental programme

| Experiment | Focus | Sample | Status |
|:-:|---|---|:-:|
| **D-001** | Baseline HHI/Impact on C1-C10 | 10 configs | Executed |
| **D-002** | Functional resilience (C6 variants) | 4 configs | Executed |
| **D-003** | Type B isolation (C8, C9, C10, C9_var) | 4 configs | Executed |

### v0.1.0 experimental series (CLOSED)

| Experiment | Focus | Scenario | Status |
|:-:|---|---|:-:|
| **D-001** | HHI/Impact on 10 baseline configs | C1-C10 | CLOSED |
| **D-002** | HHI vs Impact on C6 substitutes | C6_0, C6_1, C6_2, C6_3 | CLOSED |
| **D-003** | Type B isolation | C8, C9, C10, C9_var | CLOSED |

See [reports/README.md](reports/README.md) for per-experiment results, frozen files, and generalization limits.

**Reproducibility snapshot**

| Check | Result |
|---|---|
| Test suite | `388 / 388 passed` |
| Figure scripts | Deterministic (JSON records) |
| Paper PDF | Generated from Markdown |
| DOI | `10.5281/zenodo.25081572` |

---

## Installation

Requires Python 3.10+.

**From source (development)**

```bash
git clone https://github.com/gitdeeper16/CryptoDiversity.git
cd CryptoDiversity
pip install -e ".[dev]"
```

## Quickstart

Run from the repository root so that `src.cryptodiversity` resolves.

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

**Reproduce all experiments**

```bash
PYTHONPATH=src python3 scripts/run_d001_baseline.py
PYTHONPATH=src python3 scripts/run_d002_resilience.py
PYTHONPATH=src python3 scripts/run_d003_type_b.py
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
│   └── AsPredicted #330842.pdf
│
├── figures/
│   ├── Figure_01_System_Model.png
│   ├── Figure_02_HHI_vs_Impact_Baseline.png
│   ├── Figure_03_Count_vs_Diversity.png
│   ├── Figure_04_HHI_vs_Impact_C6.png
│   ├── Figure_05_Type_A_vs_Type_B.png
│   └── Figure_06_Implementation_Exposure.png
│
├── reports/
│   ├── README.md
│   ├── d001_frozen.md
│   ├── d001_baseline.json
│   ├── d001_summary.json
│   ├── d002_frozen.md
│   ├── d002_baseline.json
│   ├── d002_summary.json
│   ├── d003_frozen.md
│   ├── d003_baseline.json
│   └── d003_summary.json
│
├── src/cryptodiversity/
│   ├── __init__.py
│   ├── taxonomy.py
│   ├── config.py
│   ├── validate.py
│   ├── metrics.py
│   ├── report.py
│   └── cli.py
│
├── scripts/
│   ├── run_d001_baseline.py
│   ├── run_d002_resilience.py
│   └── run_d003_type_b.py
│
└── tests/
    ├── fixtures/configs/
    ├── fixtures/configs/invalid/
    ├── test_ground_truth.py
    ├── test_independence.py
    ├── test_validation.py
    ├── test_edge_cases.py
    ├── test_cli.py
    └── test_taxonomy_consistency.py
```

## Testing and verification

| Element | Status |
|---|:-:|
| Taxonomy (3 families, 6 algorithms, 6 bindings) | Complete |
| Config model + structural validation | Complete |
| Semantic validation (17 error codes) | Complete |
| HHI (Type A concentration) | Complete |
| Impact (Type A consequence) | Complete |
| Exposure (Type B concentration) | Complete |
| ImplImpact (Type B consequence) | Complete |
| CLI (validate, analyze, analyze-dir) | Complete |
| D-001 | Executed (CLOSED) |
| D-002 | Executed (CLOSED) |
| D-003 | Executed (CLOSED) |
| Automated tests | 388 / 388 passed |
| Figures 1 to 6 | Generated |
| Paper (Markdown draft) | Written |
| Pre-registration (AsPredicted #330,842) | Published |
| DOI | 10.5281/zenodo.25081572 |

```bash
PYTHONPATH=src pytest tests/ -q
# 388 passed
```

## What this repository does not claim

- That real-world validation has been done.
- That HHI should be abandoned.
- That the three families are independent in all mathematical senses.
- That Exposure and Impact are numerically independent in v0.1.0 (they are equal by construction).
- That any specific configuration is "more secure".
- That the model captures all forms of risk concentration.
- A CRQC date forecast.
- Production deployment or operational readiness.
- A general-purpose cryptographic inventory tool.

## Threats to validity

| # | Threat | Description |
|:-:|---|---|
| T1 | Synthetic configurations | 18 total, designed to isolate specific properties. |
| T2 | Broad-family taxonomy only | Subtypes (Module-LWE vs NTRU) are documented but not separated. |
| T3 | Exposure == Impact in v0.1.0 | By modeling assumption (no alternative implementation paths). |
| T4 | Whole-library scope | Type B is measured at whole-library granularity only. |
| T5 | No real deployment data | All configurations are synthetic. |
| T6 | Single tool implementation | cryptodiversity 0.1.0. |

## Related work

| Area | References | Role |
|---|---|---|
| Post-quantum standards | NIST FIPS 203, 204, 205 | Algorithm definitions |
| Code-based fallback | NIST HQC selection (2025) | Diversity argument |
| Threat framing | Mosca (2018); NIST IR 8547 | Motivation |
| PQC deployment | ETSI TR 104 016 | Standards context |
| Risk concentration | Herfindahl-Hirschman Index | HHI metric |
| Scheduling stability | Herroelen & Leus (2005) | Conceptual analogy |

## Citation

Machine-readable metadata is in [`CITATION.cff`](CITATION.cff).

**APA**

> Baladi, S. (2026). *CryptoDiversity: Cryptographic Assumption Concentration and Dependency Risk Analysis* (Version 0.1.0). Zenodo. https://doi.org/10.5281/zenodo.25034665

<details>
<summary><b>BibTeX (paper)</b></summary>

```bibtex
@misc{baladi2026cryptodiversity,
  author    = {Baladi, Samir},
  title     = {CryptoDiversity: Cryptographic Assumption Concentration and Dependency Risk Analysis},
  year      = {2026},
  version   = {0.1.0},
  publisher = {Zenodo},
  doi       = {10.5281/zenodo.25034665},
  url       = {https://doi.org/10.5281/zenodo.25034665}
}
```

</details>

**Related identifiers**

| Resource | Identifier | Type |
|---|---|:-:|
| Zenodo (CryptoDiversity) | [10.5281/zenodo.25034665](https://doi.org/10.5281/zenodo.25034665) | DOI |
| Figshare (CryptoDiversity) | [10.6084/m9.figshare.35273260](https://doi.org/10.6084/m9.figshare.35273260) | DOI |
| Zenodo (v0.3.0) | [10.5281/zenodo.25081572](https://doi.org/10.5281/zenodo.25081572) | DOI |
| Zenodo (v0.2.0-beta) | [10.5281/zenodo.25080175](https://doi.org/10.5281/zenodo.25080175) | DOI |
| Zenodo (v0.1.0) | [10.5281/zenodo.25034665](https://doi.org/10.5281/zenodo.25034665) | DOI |
| Zenodo (all versions) | [10.5281/zenodo.25034664](https://doi.org/10.5281/zenodo.25034664) | DOI |
| PyPI (CryptoDiversity) | [cryptodiversity](https://pypi.org/project/cryptodiversity/) | Package |
| AsPredicted | [https://aspredicted.org/vp7qa4.pdf](https://aspredicted.org/vp7qa4.pdf) | Pre-registration |
| ORCID | [0009-0003-8903-0029](https://orcid.org/0009-0003-8903-0029) | ORCID |

## Author

**Samir Baladi** — Principal Investigator, Lead Developer
Ronin Institute / Rite of Renaissance

| Resource | Link |
|---|---|
| Email | gitdeeper@gmail.com |
| ORCID | [0009-0003-8903-0029](https://orcid.org/0009-0003-8903-0029) |
| Zenodo | [10.5281/zenodo.25081572](https://doi.org/10.5281/zenodo.25081572) |
| Figshare | [10.6084/m9.figshare.35273260](https://doi.org/10.6084/m9.figshare.35273260) |
| OSF | [10.17605/OSF.IO/PJ7XE](https://doi.org/10.17605/OSF.IO/PJ7XE) |
| PyPI | [cryptodiversity](https://pypi.org/project/cryptodiversity/) |
| AsPredicted | [330,842](https://aspredicted.org/vp7qa4.pdf) |
| GitHub | [gitdeeper16/CryptoDiversity](https://github.com/gitdeeper16/CryptoDiversity) |
| GitLab | [gitdeeper16/CryptoDiversity](https://gitlab.com/gitdeeper16/CryptoDiversity) |
| Gitea | [gitdeeper16/CryptoDiversity](https://gitea.com/gitdeeper16/CryptoDiversity) |
| Codeberg | [gitdeeper16/CryptoDiversity](https://codeberg.org/gitdeeper16/CryptoDiversity) |
| Bitbucket | [gitdeeper16/CryptoDiversity](https://bitbucket.org/gitdeeper16/CryptoDiversity) |

## Pre-registration

This study is pre-registered on AsPredicted:

- **AsPredicted #330,842**: [https://aspredicted.org/vp7qa4.pdf](https://aspredicted.org/vp7qa4.pdf)
- **Date**: 2026-12-09
- **Status**: Anonymous (for blind peer-review)
- **Local copy**: `docs/AsPredicted #330842.pdf`

The pre-registration covers D-001 (baseline HHI/Impact), D-002 (functional resilience), and D-003 (Type B isolation).

## Experiments — status snapshot

The experimental series **D-001 .. D-003 is CLOSED**. For per-experiment scope, results, frozen files, and generalization limits, see [reports/README.md](reports/README.md).

| Experiment | Status | Detail |
|------------|--------|--------|
| D-001 | CLOSED | [reports/README.md](reports/README.md#d-001) |
| D-002 | CLOSED | [reports/README.md](reports/README.md#d-002) |
| D-003 | CLOSED | [reports/README.md](reports/README.md#d-003) |
| D-004 | CLOSED | [reports/README.md](reports/README.md#d-004--alternative-implementation-paths-v020) |
| D-005 | CLOSED | [reports/README.md](reports/README.md#d-005--total-implementation-failure-model-boundary-analysis-v020) |
| D-006 | CLOSED | [reports/README.md](reports/README.md#d-006--shared-dependency-failure-model-boundary-analysis-v020) |

No reopening of D-001..D-003. The open questions listed in [reports/README.md](reports/README.md) are independent research opportunities, not commitments.

## License

Documentation and papers: **CC BY 4.0**. Code: **MIT** (see [LICENSE](LICENSE)).

---

<div align="center">

**CryptoDiversity v0.1.0**: cryptographic assumption concentration and dependency risk analysis.

© 2026 Samir Baladi · Ronin Institute / Rite of Renaissance

DOI: 10.5281/zenodo.25081572 (v0.3.0) · All versions: 10.5281/zenodo.25034664 · Figshare: 10.6084/m9.figshare.35273260 · OSF: 10.17605/OSF.IO/PJ7XE · PyPI: cryptodiversity · AsPredicted #330,842 · ORCID: 0009-0003-8903-0029

</div>
