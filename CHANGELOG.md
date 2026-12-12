## [0.8.0] - 2026-12-12

### Added
- **Migration Scheduling** (v0.8.0 core feature).
- `migration_dependencies`, `migration_duration`, `resource_capacity`, `resource_demand` fields in Configuration.
- `scheduling.py`: `MigrationSchedule`, `ScheduledTask`, `compute_schedule` (Serial SGS).
- `MigrationSchedule` field in `Report`.
- `analyze(with_schedule=False)` opt-in.
- CLI `--with-schedule` flag.
- Validation codes: E70-E74.
- V8-01 experiment (4 scenarios: A/B/C/D).
- Spec: `docs/v0.8.0/migration_scheduling_spec.md` (340 lines).
- Paper: `docs/v0.8.0/paper_v0.8.0.md` + `.pdf` (251 lines).

### Changed
- 551 -> 571 tests passing
- Coverage 86%

### Preserved
- Full backward compatibility: v0.1.0-v0.7.0 configurations produce identical metrics in v0.8.0 when no migration_duration is declared.
- No change to any prior metric.

### Test count
- v0.7.0: 551 tests, 88% coverage.
- v0.8.0: **571 tests, 86% coverage**.

### V8-01 result
- A (no deps, no limits): feasible=True, makespan=3.0 (parallel)
- B (linear chain): feasible=True, makespan=3.0 (serial)
- C (resource bottleneck): feasible=True, makespan=3.0 (serial)
- D (cycle): feasible=False, errors=[E71_CYCLE]

Priority != scheduled order. A component may have high priority but cannot be scheduled until dependencies complete and resources are available.

### DOI
- Zenodo (v0.8.0, reserved): 10.5281/zenodo.25122296
- Builds on: v0.7.0 (10.5281/zenodo.25116899)

## [0.7.0] - 2026-12-12

### Added
- **Temporal Correlation** (v0.7.0 core feature).
- `CorrelationInterval` dataclass (group_id, start, end, affected, note).
- `temporal_horizon`, `time_unit`, `correlation_intervals` fields in Configuration.
- `temporal.py` module with:
  - `groups_at(config, t)` — active groups at time t.
  - `affected_at(config, t)` — union of affected components at t.
  - `coverage_at(config, t)` — fraction of components affected at t.
  - `change_points(config)` — sorted list of membership change times.
  - `TemporalDomainError` — raised for out-of-domain queries (E63).
- `TemporalResult` and `TemporalCoveragePoint` dataclasses.
- `compute_temporal(config)` in report.py.
- `analyze(with_temporal=False)` opt-in.
- CLI `--with-temporal` flag.
- Validation codes: E60, E61, E62, E63, E64.
- V7-01 experiment (4 scenarios: A/B/C/D).
- Spec: `docs/v0.7.0/temporal_correlation_spec.md`.
- Paper: `docs/v0.7.0/paper_v0.7.0.md` + `.pdf`.

### Changed
- 523 -> 551 tests passing
- Coverage 88%

### Preserved
- Full backward compatibility: v0.1.0-v0.6.0 configurations produce identical metrics in v0.7.0 when no `temporal_horizon` is declared.
- No change to any prior metric.

### Test count
- v0.6.0: 523 tests, 90% coverage.
- v0.7.0: **551 tests, 88% coverage**.

### V7-01 result
- A (one group, full horizon): change_points = [0.0], coverage = 0.666 constant
- B (partial overlap): change_points = [0.0, 4.0, 6.0], coverage 0.666 -> 1.0 -> 0.666
- C (disjoint): change_points = [0.0, 5.0], coverage 0.666 -> 0.333
- D (starts after t_min): change_points = [3.0, 8.0], coverage 1.0 -> 0.0

Coverage(t) is dynamic. `t_min` is a change point only when some group is active at `t_min`.

### DOI
- Zenodo (v0.7.0, reserved): 10.5281/zenodo.25116899
- Builds on: v0.6.0 (10.5281/zenodo.25114780)

## [0.6.0] - 2026-12-12

### Added
- **Quantum Resource Exposure** (v0.6.0 core feature).
- `quantum_resources` field in Configuration (Dict[str, ResourceEntry]).
- `quantum_budget` field in Configuration (Dict[str, int]).
- `ResourceEntry` dataclass (state, resource_vector, source, assumption_set, note).
- `QuantumExposure` and `QuantumExposureComponent` dataclasses.
- `compute_quantum_exposure(config)` in metrics.py.
- `analyze(with_quantum_exposure=False)` opt-in.
- CLI `--with-quantum-exposure` flag.
- Validation codes: E50, E51, E52, E53.
- V6-01 experiment (4 scenarios: no budget, tiny, huge, no estimates).
- Spec: `docs/v0.6.0/resource_model.md` + `quantum_horizon_spec.md`.
- Paper: `docs/v0.6.0/paper_v0.6.0.md` + `.pdf`.

### Changed
- 476 -> 523 tests passing
- Coverage 90%

### Preserved
- Full backward compatibility: v0.1.0-v0.5.0 configurations produce identical metrics in v0.6.0 when quantum_resources/quantum_budget are absent.
- No change to any prior metric.

### Test count
- v0.5.0: 476 tests, 91% coverage.
- v0.6.0: **523 tests, 90% coverage**.

### V6-01 result
- A (no budget): exposure = not_evaluable, coverage = 0.0
- B (tiny budget): exposure = 0.0, coverage = 1.0
- C (huge budget): exposure = 1.0, coverage = 1.0
- D (no estimates): exposure = not_evaluable, coverage = 0.0

`not_evaluable` is not 0.0. `Coverage` separates coverage from exposure.

### DOI
- Zenodo (v0.6.0): 10.5281/zenodo.25114780
- Builds on: v0.5.0 (10.5281/zenodo.25087474)

## [0.5.0] - 2026-12-11

### Added
- **Overlapping Dependency Correlation** (v0.5.0 core feature).
- Correlation groups may now overlap: a dependency may belong to more than one group.
- `Impact_corr(g)`, `Impact_corr_max`, `Impact_corr(G)` operate on the larger input space.
- V5-01 experiment: disjoint vs overlapping (representational gain 1/3 -> 2/3).
- Spec: `docs/v0.5.0/dependency_overlap_spec.md` (336 lines).
- New fixtures: `v501_disjoint.json`, `v501_overlap.json`.
- New tests: `tests/test_v5_overlap.py` (11 tests).
- New experiment script: `scripts/run_v5_01.py`.

### Changed
- `validate.py`: **removed** `E42_CORRELATION_GROUP_OVERLAP` (overlap is now legal).
- `validate.py`: removed unused `seen_deps` dict.
- Tests: `test_overlap_triggers_e42` -> `test_overlap_is_valid`.
- Tests: `test_multiple_errors_reported` -> `test_overlap_does_not_trigger_e42`.
- Tests: removed `test_e42_location`.
- Test count: 458 -> 476.

### Preserved
- Full backward compatibility: v0.1.0-v0.4.0 configurations produce identical metrics in v0.5.0 when no overlap is declared.
- No transitive closure: failure of a group affects only its members.
- All v0.4.0 disjoint configurations produce identical results.

### Test count
- v0.4.0: 458 tests, 91% coverage.
- v0.5.0: **476 tests, 91% coverage**.

### V5-01 result
- Disjoint: `Impact_corr(provider-stack)` = 1/3 (C only).
- Overlapping: `Impact_corr(provider-stack)` = 2/3 (B, C).
- `combined_impact` = 1.0 in both (union is same).
- The representational gain is **1/3**, at the per-group level.

### DOI
- Zenodo (v0.5.0): 10.5281/zenodo.25087474
- Builds on: v0.4.0 (10.5281/zenodo.25082790)

## [0.4.0] - 2026-12-11

### Added

- **Dependency Correlation** (v0.4.0 core feature).
- `correlation_groups` field in `Configuration`:
  a per-group mapping from group name to a list of dependency names.
  A correlation group declares a shared failure unit: if the group
  fails, all member dependencies are modeled as failing simultaneously.
- `CorrelationGroupImpact` dataclass in `Report`:
  per-group impact, failed dependencies, and incapable components.
- `CorrelationBounds` dataclass in `Report`:
  per-group impacts, `Impact_corr_max`, `Impact_corr(G)`, and
  `combined_incapable`.
- `Impact_corr(g)` metric: impact of a single correlation group
  failing as a unit.
- `Impact_corr_max` metric: maximum single-group impact.
- `Impact_corr(G)` metric: combined impact of all declared groups
  failing simultaneously.
- `compute_impact_corr(config, group)` in `metrics.py`.
- `compute_impact_corr_all(config)` in `metrics.py`.
- `analyze(config, scenario=None, with_bounds=False, with_correlation=False)`:
  - `with_correlation=True` computes `Report.correlation` when
    `correlation_groups` is present.
  - Default is `False` (opt-in, unchanged behavior from v0.3.0).
- CLI: `--with-correlation` flag on `analyze` command.
- 3 new error codes:
  - `E40_CORRELATION_GROUP_EMPTY`
  - `E41_CORRELATION_GROUP_UNKNOWN_DEP`
  - `E42_CORRELATION_GROUP_OVERLAP`
- `scripts/run_v4_01.py`: reproduces V4-01 (independent vs correlated).
- `reports/v4_01_A.json`: independent configuration (no groups).
- `reports/v4_01_B.json`: correlated configuration (one shared unit).
- `reports/v4_01_summary.json`: experiment summary and gap.
- 9 new tests in `tests/test_correlation_metrics.py` (V4-03).
- 21 regression tests in `tests/test_v4_regression.py` (V4-05).
- Spec: `docs/v0.4.0/dependency_correlation_spec.md` (369 lines).
- Paper: `docs/v0.4.0/paper_v0.4.0.md` + `.pdf` (325 lines).

### Changed

- `validate.py`: `validate_config` calls `_validate_correlation_groups`.
- `report.py`: `analyze` gains `with_correlation` parameter.
- `report.py`: `report_to_dict` includes `correlation` block when present.
- `cli.py`: `--with-correlation` flag added to `analyze`.
- `pyproject.toml`: version `0.3.0` -> `0.4.0`, DOI `25081572` -> `25082790`.
- Test count: 388 -> 458.

### Preserved

- Full backward compatibility: v0.1.0, alpha, beta, and v0.3.0
  configurations produce identical metrics in v0.4.0 when no
  `correlation_groups` are declared.
- Regression invariant verified: `analyze(config)` with default
  parameters sets `Report.correlation = None`.
- All 388 v0.1.0-v0.3.0 tests pass unchanged.

### Test count

- v0.1.0: 148 tests, 94% coverage.
- v0.2.0-alpha: 169 tests, 94% coverage.
- v0.2.0-beta: 255 tests, 91% coverage.
- v0.3.0: 388 tests, 91% coverage.
- v0.4.0: **458 tests, 91% coverage**.

### V4-01 result

- Configuration A (independent): `correlation = None`.
  Independent upper bound for a single failure = 0.5.
- Configuration B (correlated): `correlation.max_impact = 1.0`,
  `max_group = shared-runtime`.
  Correlated upper bound for the same failure = 1.0.
- Hidden resilience loss: **0.5**. Computable, not merely asserted.

### DOI

- Zenodo (v0.4.0, reserved): 10.5281/zenodo.25082790
- Builds on: v0.3.0 (10.5281/zenodo.25081572)

---

## [0.3.0] - 2026-12-11

### Added

- **Dependency Uncertainty** (v0.3.0 core feature).
- `dependency_uncertainty` field in `Configuration`:
  a per-implementation mapping with `declared` and `possible` lists.
- `DependencyUncertaintyEntry` dataclass.
- `Impact_min(d)` and `Impact_max(d)` metrics:
  - `Impact_min`: impact under declared-only knowledge.
  - `Impact_max`: impact under declared-plus-possible knowledge.
- `UncertaintyBounds` dataclass in `Report`.
- `analyze(config, scenario, with_bounds=False)`:
  - `with_bounds=True` requires a scenario (ValueError otherwise).
- CLI: `--with-bounds` flag on `analyze`.
- 7 new error codes:
  - `DEPENDENCY_UNCERTAINTY_INVALID_TYPE`
  - `DEPENDENCY_UNCERTAINTY_UNKNOWN_IMPLEMENTATION`
  - `DEPENDENCY_UNCERTAINTY_INVALID_SECTION`
  - `DEPENDENCY_UNCERTAINTY_INVALID_LIST`
  - `DEPENDENCY_UNCERTAINTY_INVALID_NAME`
  - `DEPENDENCY_UNCERTAINTY_DUPLICATE`
  - `DEPENDENCY_UNCERTAINTY_DECLARED_MISMATCH`
- `scripts/run_v3_full_gap.py`: reproduces the 0-to-1 gap.
- `reports/v3_full_gap.json`: engine results.
- 100 new tests (V3-01 through V3-05).
- Spec: `docs/v0.3.0/dependency_uncertainty_spec.md` (438 lines).
- Paper: `docs/v0.3.0/paper_v0.3.0.md` + `.pdf` (10 pages).

### Changed

- `validate.py`: `validate_scenario` accepts possible dependencies.

### Preserved

- Full backward compatibility: v0.1.0, alpha, and beta configurations
  produce identical metrics in v0.3.0 when no possible dependencies
  are declared.
- Regression invariant: `Impact_min = Impact_max = Impact_B+` when
  every possible list is empty. Verified by 90 regression tests.
- All 255 beta tests pass unchanged.

### Test count

- v0.1.0: 148 tests, 94% coverage.
- v0.2.0-alpha: 169 tests, 94% coverage.
- v0.2.0-beta: 255 tests, 91% coverage.
- v0.3.0: **388 tests, 91% coverage**.

### V3-05 result

- Full 0-to-1 gap reproduced inside the engine.
- `Impact_min = 0.0`, `Impact_max = 1.0`.
- The gap is computable, not merely asserted.

### DOI

- Zenodo (v0.3.0): 10.5281/zenodo.25081572
- Builds on: v0.2.0-beta (10.5281/zenodo.25080175)

---

## [0.2.0-beta] - 2026-12-11

### Added

- **Dependency-Aware Resilience** (v0.2.0-beta core feature).
- `implementation_dependencies` field in `Configuration`:
  a mapping from implementation labels to their declared transitive
  dependencies.
- `Scenario` dataclass with two optional lists:
  `failed_implementations`, `failed_dependencies`.
- `validate_scenario(config, scenario)` in `validate.py`.
- 9 new error codes:
  - `IMPLEMENTATION_DEPENDENCIES_INVALID_TYPE`
  - `IMPLEMENTATION_DEPENDENCIES_UNKNOWN_IMPLEMENTATION`
  - `IMPLEMENTATION_DEPENDENCIES_INVALID_LIST`
  - `IMPLEMENTATION_DEPENDENCIES_INVALID_NAME`
  - `IMPLEMENTATION_DEPENDENCIES_DUPLICATE`
  - `FAILURE_SCENARIO_INVALID_TYPE`
  - `FAILURE_SCENARIO_UNKNOWN_IMPLEMENTATION`
  - `FAILURE_SCENARIO_UNKNOWN_DEPENDENCY`
  - `FAILURE_SCENARIO_EMPTY_NAME`
  - `FAILURE_SCENARIO_NON_STRING`
- 5 dependency-aware metric functions in `metrics.py`:
  - `_dependencies_of(config, impl)`
  - `affected_implementations(config, scenario)`
  - `is_path_available(config, scenario, path)`
  - `component_is_capable_under_scenario(config, scenario, component)`
  - `compute_impact_scenario(config, scenario)` (returns `Impact_B+`)
  - `compute_impact_alpha_as_scenario(config, impl)` (regression helper)
- `ScenarioImpact` dataclass in `report.py`.
- `Report.scenario_impact` (Optional).
- `analyze(config, scenario=None)` Python API.
- CLI: `--scenario PATH` on `analyze` command.
- `scripts/run_beta05_d006.py`: reproduces D-006 inside the engine.
- `reports/beta05_summary.json`: engine results for D-006.
- 28 regression tests (`tests/test_beta04_regression.py`).
- 62 new tests (BETA-01 through BETA-05).
- Spec: `docs/v0.2.0/dependency_aware_resilience_spec.md` (715 lines).
- Paper: `docs/v0.2.0/paper_v0.2.0-beta.md` + `.pdf` (11 pages).

### Changed

- `validate.py`: `used_implementations` now includes path implementations.
- `metrics.py`: `affected_implementations` includes path implementations.

### Preserved

- Full backward compatibility: v0.1.0 and v0.2.0-alpha configurations
  produce identical metrics in v0.2.0-beta.
- Regression invariant verified: `Impact_B+` with a single
  implementation and no dependencies equals `Impact_B(i)`.
- All 169 v0.1.0 tests and 41 alpha tests pass unchanged.

### Test count

- v0.1.0: 148 tests, 94% coverage.
- v0.2.0-alpha: 169 tests, 94% coverage.
- v0.2.0-beta: **255 tests, 91% coverage**.

### BETA-05 result

- D006_A: alpha=0.0, beta=0.0 (matches D-006 analytical).
- D006_B: alpha=0.0, beta=1.0 (gap appears in engine).
- D006_C: alpha=0.0, beta=0.0 (matches D-006 analytical).

The Apparent vs Dependency-Aware gap is now computable inside the
engine.

### DOI

- Zenodo (v0.2.0-beta): 10.5281/zenodo.25080175

---

## [0.2.0-alpha] - 2026-12-10

### Added

- **Path-Aware Implementation Resilience** (v0.2.0 core feature).
- `ImplementationPath` dataclass: `(algorithm, implementation)` pairs.
- `implementation_paths` field on `Requirement` (optional, per requirement).
- Normalization: configurations without explicit paths inherit the
  component-level `implementation` as a single path.
- 6 new validation error codes:
  - `IMPLEMENTATION_PATHS_EMPTY`
  - `IMPLEMENTATION_PATH_MISSING_ALGORITHM`
  - `IMPLEMENTATION_PATH_MISSING_IMPLEMENTATION`
  - `IMPLEMENTATION_PATH_UNKNOWN_ALGORITHM`
  - `IMPLEMENTATION_PATH_DUPLICATE`
  - `IMPLEMENTATION_PATH_FUNCTION_MISMATCH`
- `component_is_capable_under_impl` (AND over all requirements).
- `compute_impl_impact` is now path-aware: `Exposure != Impact_B` is possible.
- `compute_impl_resilience`: `R(i) = 1 - Impact_B(i)`.
- `ImplementationResilience` dataclass in `Report`.
- JSON/CSV serialization of resilience.
- 21 new tests (`tests/test_implementation_paths.py`).
- Spec: `docs/v0.2.0/implementation_paths_spec.md` (522 lines).
- **D-004** experiment: Alternative Implementation Paths.
  - D004_A: single path, Exposure == Impact_B (v0.1.0 degeneracy).
  - D004_B: two paths, Exposure = 1.0, Impact_B = 0.0.
  - D004_C: KEM has alternative, SIG does not -> Impact_B = 1.0.

### Changed

- `_WARNING_NO_ALT_IMPL` updated to reflect v0.2.0 behavior.
- `tests/test_edge_cases.py` updated (`v0.1.0` -> `v0.2.0` in scope error messages).

### Preserved

- Full backward compatibility: v0.1.0 configurations produce identical
  metrics in v0.2.0 (single-path degeneracy).
- All 148 v0.1.0 tests pass unchanged.

### Test count

- v0.1.0: 148 tests, 94% coverage.
- v0.2.0-alpha: **169 tests, 94% coverage**.

### D-004

- Three configurations: D004_A (single path), D004_B (two paths),
  D004_C (KEM alt, SIG no alt).
- Result: Exposure = 1.0 for all three, Impact_B differs (1.0 vs 0.0).
- AND semantics confirmed: D004_C loses capability despite KEM
  alternative.
- Frozen record: `reports/d004_frozen.md`.
- Results: `reports/d004_summary.json`.

### D-005

- Three configurations: D005_A (reference), D005_B (shared impl,
  partial alternatives), D005_C (multi-requirement AND).
- Result: Exposure = 1.0 throughout; Impact_B = 1.0, 0.333, 1.0.
- Model boundary documented: partial implementation failure and shared
  dependencies are not represented.
- Frozen record: `reports/d005_frozen.md`.
- Results: `reports/d005_summary.json`.

### D-006

- Three configurations: D006_A (independent), D006_B (shared
  dependency), D006_C (third independent path).
- Result: Impact_alpha = 0.0 throughout; Impact_shared = 0.0, 1.0, 0.0.
- Gap of 1.0 in D006_B: Apparent Implementation Resilience disappears
  under Dependency-Aware analysis.
- Distinguishes *Apparent* vs *Dependency-Aware* Resilience.
- Frozen record: `reports/d006_frozen.md`.
- Results: `reports/d006_summary.json`.

### Paper

- `docs/v0.2.0/paper_v0.2.0.md` — Path-Aware Implementation Resilience.
- `docs/v0.2.0/paper_v0.2.0.pdf` — 14 pages, generated via pandoc +
  weasyprint.

---

## [Unreleased]

### Experimental series D-001 .. D-003 (CLOSED)

- D-001 (Baseline HHI/Impact on C1-C10): 10/10 PASS. Frozen.
- D-002 (Functional Resilience under Substitute Diversity): HHI
  constant, Impact varies with substitute family. Frozen.
- D-003 (Type B Isolation): Type B independent of Type A. Exposure
  = Impact numerically in v0.1.0 (modeling assumption). Frozen.

### Added

- `docs/crypto_taxonomy.md` — families, algorithms, configurations,
  metrics (v0.1.0-draft).
- `docs/tool_spec.md` — API, CLI, validation, test plan
  (v0.1.0-draft).
- `docs/paper_cryptodiversity.md` — draft paper.
- `src/cryptodiversity/` — 7 modules (taxonomy, config, validate,
  metrics, report, cli, __init__).
- `tests/` — 128 tests + 18 fixtures.
- `scripts/run_d001_baseline.py`, `run_d002_resilience.py`,
  `run_d003_type_b.py` — experiment scripts.
- `reports/d001_*.{md,json}`, `d002_*.{md,json}`, `d003_*.{md,json}`
  — frozen records.
- `figures/` — 6 publication figures (PNG).
- `.gitignore` — Python, testing, backups, temp.

### Configuration

- 10 baseline configurations (C1-C10).
- 4 D-002 variants (C6_0, C6_1, C6_2, C6_3).
- 1 D-003 variant (C9_var).
- 14 invalid fixtures.

### Metrics

- Type A: HHI (Primary-Family Concentration), Family Failure Impact.
- Type B: Implementation Exposure, Implementation Failure Impact
  (whole_library scope in v0.1.0).

### DOI

- Zenodo: 10.5281/zenodo.25034665

### Status

EXPERIMENTALLY COMPLETE (v0.1.0 experimental scope closed).

---

## [v0.0.1] - 2026-12-10

- Initial design phase (taxonomy + tool spec).
