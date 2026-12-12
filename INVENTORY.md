# CryptoDiversity Repository Inventory

**CryptoDiversity: Cryptographic Assumption Concentration and Dependency Risk Analysis**

Version: 0.8.0
Date: 2026-12-12

---

## Core code (src/cryptodiversity/)

| File | Purpose |
|------|---------|
| `__init__.py` | Package entry point |
| `taxonomy.py` | Families, algorithms, functional bindings |
| `config.py` | Dataclasses, `load_config`, `ConfigFormatError` |
| `validate.py` | Semantic validation (17 v0.1.0 + 5 v0.2.0-beta + 7 v0.3.0 + 3 v0.4.0 + 4 v0.6.0 + 1 v0.7.0 error codes) |
| `scheduling.py` | v0.8.0 migration scheduling: `MigrationSchedule`, `ScheduledTask`, `compute_schedule` (Serial SGS) |
| `temporal.py` | v0.7.0 temporal correlation: `groups_at`, `affected_at`, `coverage_at`, `change_points`, `TemporalDomainError` |
| `metrics.py` | HHI, Impact, Exposure, ImplImpact, Impact_B+, Impact_min, Impact_max, Impact_corr, Quantum_Resource_Exposure |
| `report.py` | `Report`, `analyze`, `analyze_checked`, `UncertaintyBounds`, `CorrelationBounds`, `QuantumExposure`, `TemporalResult` |
| `cli.py` | CLI: validate, analyze, analyze-dir, --scenario, --with-bounds, --with-correlation, --with-quantum-exposure, --with-temporal |

## Tests (tests/)

| File | Purpose | Count |
|------|---------|-------|
| `test_ground_truth.py` | C1-C10 expected values | 21 |
| `test_independence.py` | HHI vs Impact independence | 4 |
| `test_validation.py` | Error codes | 25 |
| `test_edge_cases.py` | Boundary conditions | 10 |
| `test_cli.py` | CLI commands (subprocess) | 14 |
| `test_cli_inprocess.py` | CLI commands (in-process, coverage) | 20 |
| `test_taxonomy_consistency.py` | Taxonomy consistency | 50 |
| `test_implementation_paths.py` | v0.2.0 paths, validation, metrics | 21 |
| `test_implementation_dependencies.py` | v0.2.0-beta dependencies | 10 |
| `test_scenario.py` | Failure scenario validation | 15 |
| `test_scenario_metrics.py` | Dependency-aware metrics | 19 |
| `test_report_scenario.py` | Scenario in Report | 8 |
| `test_cli_scenario.py` | CLI --scenario | 6 |
| `test_beta04_regression.py` | Beta regression tests | 28 |
| `test_dependency_uncertainty.py` | v0.3.0 schema + validation | 13 |
| `test_uncertainty_metrics.py` | Impact_min, Impact_max | 16 |
| `test_uncertainty_report.py` | UncertaintyBounds in Report/CLI | 12 |
| `test_v3_regression.py` | v0.3.0 regression | 90 |
| `test_correlation_validation.py` | v0.4.0 schema + validation | 12 |
| `test_correlation_metrics.py` | v0.4.0 metrics | 9 |
| `test_v4_regression.py` | v0.4.0 regression | 21 |
| `test_v5_overlap.py` | v0.5.0 overlap tests | 11 |
| `test_quantum_validation.py` | v0.6.0 schema + validation | 10 |
| `test_quantum_metrics.py` | v0.6.0 metrics | 9 |
| `test_cli_quantum.py` | v0.6.0 CLI | 4 |
| `test_temporal_validation.py` | v0.7.0 schema + validation | 12 |
| `test_temporal_metrics.py` | v0.7.0 metrics | 13 |
| `test_cli_temporal.py` | v0.7.0 CLI | 3 |
| `test_scheduling_validation.py` | v0.8.0 schema + validation | 8 |
| `test_scheduling_metrics.py` | v0.8.0 metrics | 8 |
| `test_cli_scheduling.py` | v0.8.0 CLI | 4 |
| **Total** | | **571** |

## Fixtures (tests/fixtures/configs/)

### Valid configurations
- `C1.json` through `C10.json` (D-001 baseline)
- `C6_0.json`, `C6_1.json`, `C6_2.json`, `C6_3.json` (D-002)
- `C9_var.json` (D-003)

### v0.2.0 configurations (tests/fixtures/configs/v0.2.0/)
- `alt_paths_single.json`
- `alt_paths_multi_req.json`
- `d004_a_single.json`
- `d004_b_alt.json`
- `d004_c_mixed.json`
- `d005_a_ref.json`
- `d005_b_shared.json`
- `d005_c_multi_req.json`
- `d006_a_independent.json`
- `d006_b_shared.json`
- `d006_c_third_independent.json`

### v0.2.0-beta configurations (tests/fixtures/configs/v0.2.0-beta/)
- `deps_valid.json`
- `d006_a_independent.json`
- `d006_b_shared.json`
- `d006_c_third_independent.json`

### v0.3.0 configurations (tests/fixtures/configs/v0.3.0/)
- `uncertainty_valid.json`
- `v3_full_gap.json`

### v0.4.0 configurations (tests/fixtures/configs/v0.4.0/)
- `corr_valid.json`
- `corr_empty.json`
- `corr_unknown_dep.json`
- `corr_overlap.json`
- `corr_no_groups.json`
- `v401_A.json`
- `v401_B.json`
- `v501_disjoint.json`
- `v501_overlap.json`

### v0.6.0 configurations (tests/fixtures/configs/v0.6.0/)
- `qr_valid.json`
- `qr_unknown_algo.json`
- `qr_missing_source.json`
- `qr_bad_dim.json`
- `qr_inconsistent.json`
- `qr_no_field.json`

### Invalid configurations (tests/fixtures/configs/invalid/)
14 files exercising the v0.1.0 validation error codes.

## Experiments (scripts/)

| Script | Experiment |
|--------|------------|
| `run_d001_baseline.py` | D-001: HHI/Impact on C1-C10 |
| `run_d002_resilience.py` | D-002: Functional Resilience |
| `run_d003_type_b.py` | D-003: Type B Isolation |
| `run_d004_impl_paths.py` | D-004: Alternative Implementation Paths |
| `run_d005_total_failure.py` | D-005: Total Implementation Failure |
| `run_d006_shared_deps.py` | D-006: Shared Dependency Failure |
| `run_beta05_d006.py` | BETA-05: D-006 in dependency-aware engine |
| `run_v3_full_gap.py` | V3-05: full 0-to-1 uncertainty gap |
| `run_v4_01.py` | V4-01: independent vs correlated (0.5 -> 1.0) |
| `run_v5_01.py` | V5-01: disjoint vs overlapping (1/3 -> 2/3) |
| `run_v6_01.py` | V6-01: quantum resource exposure (4 scenarios) |
| `run_v8_01.py` | V8-01: migration scheduling (4 scenarios: A/B/C/D) |
| `run_v7_01.py` | V7-01: temporal correlation (4 scenarios: A/B/C/D) |

## Reports (reports/)

| File | Content |
|------|---------|
| `README.md` | Per-experiment scope, results, limits |
| `d001_frozen.md` + `d001_baseline.json` + `d001_summary.json` | D-001 frozen record |
| `d002_frozen.md` + `d002_baseline.json` + `d002_summary.json` | D-002 frozen record |
| `d003_frozen.md` + `d003_baseline.json` + `d003_summary.json` | D-003 frozen record |
| `d004_frozen.md` + `d004_summary.json` | D-004 frozen record (v0.2.0) |
| `d005_frozen.md` + `d005_summary.json` | D-005 frozen record (v0.2.0) |
| `d006_frozen.md` + `d006_summary.json` | D-006 frozen record (v0.2.0) |
| `beta05_summary.json` | BETA-05 engine results |
| `v3_full_gap.json` | V3-05 full 0-to-1 gap results |
| `v4_01_A.json` + `v4_01_B.json` + `v4_01_summary.json` | V4-01 experiment records |
| `v5_01_disjoint.json` + `v5_01_overlap.json` + `v5_01_summary.json` | V5-01 experiment records |
| `v6_01_A_no_budget.json` + `v6_01_B_tiny_budget.json` + `v6_01_C_huge_budget.json` + `v6_01_D_no_estimates.json` + `v6_01_summary.json` | V6-01 experiment records |
| `v7_01_A.json` + `v7_01_B.json` + `v7_01_C.json` + `v7_01_D.json` + `v7_01_summary.json` | V7-01 experiment records |
| `v8_01_A.json` + `v8_01_B.json` + `v8_01_C.json` + `v8_01_D.json` + `v8_01_summary.json` | V8-01 experiment records |

## Documentation (docs/)

| File | Content |
|------|---------|
| `crypto_taxonomy.md` | Families, algorithms, configurations, metrics |
| `tool_spec.md` | API, CLI, validation, test plan |
| `paper_cryptodiversity.md` | Draft paper (v0.1.0) |
| `paper_cryptodiversity_v0.1.0.pdf` | Paper PDF (v0.1.0) |
| `v0.2.0/implementation_paths_spec.md` | v0.2.0-alpha specification |
| `v0.2.0/paper_v0.2.0.md` | v0.2.0-alpha paper (Markdown) |
| `v0.2.0/paper_v0.2.0.pdf` | v0.2.0-alpha paper (PDF, 14 pages) |
| `v0.2.0/dependency_aware_resilience_spec.md` | v0.2.0-beta spec (715 lines) |
| `v0.2.0/paper_v0.2.0-beta.md` | v0.2.0-beta paper (Markdown, 480 lines) |
| `v0.2.0/paper_v0.2.0-beta.pdf` | v0.2.0-beta paper (PDF, 11 pages) |
| `v0.3.0/dependency_uncertainty_spec.md` | v0.3.0 specification (438 lines) |
| `v0.3.0/paper_v0.3.0.md` | v0.3.0 paper (Markdown, 468 lines) |
| `v0.3.0/paper_v0.3.0.pdf` | v0.3.0 paper (PDF, 10 pages) |
| `v0.4.0/dependency_correlation_spec.md` | v0.4.0 specification (369 lines) |
| `v0.4.0/paper_v0.4.0.md` | v0.4.0 paper (Markdown, 325 lines) |
| `v0.4.0/paper_v0.4.0.pdf` | v0.4.0 paper (PDF) |
| `v0.5.0/dependency_overlap_spec.md` | v0.5.0 specification (336 lines) |
| `v0.5.0/paper_v0.5.0.md` | v0.5.0 paper (Markdown, 340 lines) |
| `v0.5.0/paper_v0.5.0.pdf` | v0.5.0 paper (PDF) |
| `v0.6.0/resource_model.md` | v0.6.0 resource model and evidence catalog |
| `v0.6.0/quantum_horizon_spec.md` | v0.6.0 specification (491 lines) |
| `v0.6.0/paper_v0.6.0.md` | v0.6.0 paper (Markdown, 376 lines) |
| `v0.6.0/paper_v0.6.0.pdf` | v0.6.0 paper (PDF, 96 KB) |
| `v0.7.0/temporal_correlation_spec.md` | v0.7.0 specification (252 lines) |
| `v0.8.0/migration_scheduling_spec.md` | v0.8.0 specification (340 lines) |
| `v0.8.0/paper_v0.8.0.md` | v0.8.0 paper (Markdown, 251 lines) |
| `v0.8.0/paper_v0.8.0.pdf` | v0.8.0 paper (PDF) |
| `v0.7.0/paper_v0.7.0.md` | v0.7.0 paper (Markdown) |
| `v0.7.0/paper_v0.7.0.pdf` | v0.7.0 paper (PDF, 34 KB) |
| `AsPredicted #330842.pdf` | Pre-registration record |

## OSF registration (root)

| File | Content |
|------|---------|
| `OSF_REGISTRATION.md` | Retrospective OSF registration (DOI 10.17605/OSF.IO/PJ7XE) |

## Figures (figures/)

| File | Purpose |
|------|---------|
| `Figure_01_System_Model.png` | Framework overview |
| `Figure_02_HHI_vs_Impact_Baseline.png` | D-001 |
| `Figure_03_Count_vs_Diversity.png` | Count != diversity |
| `Figure_04_HHI_vs_Impact_C6.png` | D-002 |
| `Figure_05_Type_A_vs_Type_B.png` | Type A/B independence |
| `Figure_06_Implementation_Exposure.png` | Type B detail |
| `site-preview.png` | Mobile site preview (v0.6.0) |
| `site-desktop.png` | Desktop site preview (v0.6.0) |

---

## Identifiers

| Resource | Identifier |
|----------|-----------|
| Zenodo (v0.8.0) | [10.5281/zenodo.25122296](https://doi.org/10.5281/zenodo.25122296) |
| Zenodo (v0.7.0) | [10.5281/zenodo.25116899](https://doi.org/10.5281/zenodo.25116899) |
| Zenodo (v0.6.0) | [10.5281/zenodo.25114780](https://doi.org/10.5281/zenodo.25114780) |
| Zenodo (v0.5.0) | [10.5281/zenodo.25087474](https://doi.org/10.5281/zenodo.25087474) |
| Zenodo (v0.4.0) | [10.5281/zenodo.25082790](https://doi.org/10.5281/zenodo.25082790) |
| Zenodo (v0.3.0) | [10.5281/zenodo.25081572](https://doi.org/10.5281/zenodo.25081572) |
| Zenodo (v0.2.0-beta) | [10.5281/zenodo.25080175](https://doi.org/10.5281/zenodo.25080175) |
| Zenodo (v0.1.0) | [10.5281/zenodo.25034665](https://doi.org/10.5281/zenodo.25034665) |
| Zenodo (all versions) | [10.5281/zenodo.25034664](https://doi.org/10.5281/zenodo.25034664) |
| Figshare | [10.6084/m9.figshare.35273260](https://doi.org/10.6084/m9.figshare.35273260) |
| OSF | [10.17605/OSF.IO/PJ7XE](https://doi.org/10.17605/OSF.IO/PJ7XE) |
| AsPredicted | [#330,842](https://aspredicted.org/vp7qa4.pdf) |
| PyPI | [cryptodiversity](https://pypi.org/project/cryptodiversity/) |
| ORCID | [0009-0003-8903-0029](https://orcid.org/0009-0003-8903-0029) |

---

© 2026 Samir Baladi · Ronin Institute / Rite of Renaissance
