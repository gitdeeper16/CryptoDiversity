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
