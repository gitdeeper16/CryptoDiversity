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

## [v0.0.1] — 2026-12-10
- Initial design phase (taxonomy + tool spec).
