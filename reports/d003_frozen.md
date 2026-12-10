# D-003 — FROZEN EXPERIMENTAL RECORD

Status: FROZEN
Date: 2026-12-10
Experiment: Type B Isolation — Implementation Exposure and Failure Impact
Tool version: 0.1.0
Taxonomy version: 0.1.0-draft (status: draft)

## Purpose

Test whether Type B (implementation dependency) is an independent
axis from Type A (mathematical family dependency). In v0.1.0,
Exposure and Impact are numerically equal by construction (no
alternative implementation paths are modeled). The experiment
therefore establishes:
  (a) Type B is structurally independent of Type A.
  (b) The tool detects implementation-level concentration.
  (c) The numerical equality Exposure == Impact is an artifact of
      the v0.1.0 assumption, not a conceptual identity.

## Design

Four configurations with identical Type A structure (A=LAT, B=COD,
C=HASH, all with primary_family fixed) but different Type B
distributions:

| Config | Type B structure                           |
|--------|--------------------------------------------|
| C8     | 3 independent builds (build-a, -b, -c)     |
| C9     | 1 shared build for all 3 components        |
| C10    | 3 "liboqs-" prefixed builds (distinct)     |
| C9_var | A+B share build-ab, C has independent-c    |

## Results

Type A (identical across all four configs):
- HHI = 1/3 ≈ 0.3333
- Impact(LAT) = Impact(COD) = Impact(HASH) = 1/3 ≈ 0.3333

Type B (varies):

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

## Verification

- [1] HHI identical across C8/C9/C10/C9_var:     True
- [2] Type A Impact identical across configs:    True
- [3] C9 has 1 implementation (expected 1):      True
- [4] C10 has 3 implementations (expected 3):    True
- [5] C9_var has 2 implementations (expected 2): True
- [6] C9 single impl exposure = 1.0:             True
- [7] C10 each impl exposure = 1/3:              True
- [8] C9_var shared=2/3, independent=1/3:        True
- [9] Exposure == Impact in v0.1.0 for all:      True

## Key findings

1. **Type B is independent of Type A.** All four configs have
   identical HHI and identical Impact per family. But their Type B
   distributions are fundamentally different: from 1.0 concentration
   on a single build (C9) to 1/3 per build (C8, C10) to 2/3+1/3
   (C9_var).

2. **C8 = C10 in Type B numerically.** Both have three distinct
   implementations with exposure = impact = 1/3. The difference is
   contextual: C10 uses liboqs-prefixed builds, C8 uses generic
   build identifiers. This is a labeling difference, not a
   structural difference.

3. **Exposure == Impact in v0.1.0** because the model assumes no
   alternative implementation paths. A component assigned to
   build X loses all capability if X fails. This is a documented
   assumption, not a conceptual identity. D-003 does NOT prove that
   Exposure and Impact are numerically independent.

4. **C9_var demonstrates partial concentration.** Two components
   share a build (exposure=2/3), the third has its own
   (exposure=1/3). This is the first configuration in the series
   that shows non-uniform Type B distribution.

## Scientific interpretation

D-003 establishes that the tool exposes a second, structurally
independent axis of dependency. A configuration with low HHI (low
family concentration) can still have high Type B concentration
(e.g., all components depending on one build). C8 and C9 have
identical HHI (1/3) but very different Type B concentration
(1/3-per-build vs. 1.0-single-build).

This is the second main finding of CryptoDiversity, complementing
D-002:
  - D-002: HHI (Type A) does not capture functional resilience.
  - D-003: HHI (Type A) does not capture implementation
    concentration (Type B).

## Limits

- Exposure and Impact are numerically equal in v0.1.0 by design.
  The experiment does NOT test numerical independence; that is a
  v0.2.0 question.
- Only whole_library scope is measured.
- C8 and C10 are numerically equivalent in Type B. The distinction
  is contextual (liboqs vs generic labels), not structural.
- The experiment does not measure the relationship between Type B
  concentration and operational risk in real deployments.

## Files

- reports/d003_baseline.json
- reports/d003_summary.json
- scripts/run_d003_type_b.py
- tests/fixtures/configs/C8.json, C9.json, C10.json, C9_var.json

## Next

With D-001, D-002, D-003 complete, the experimental foundation is
established:
  - D-001: HHI/Impact baseline on C1-C10.
  - D-002: Type A independence (HHI vs functional resilience).
  - D-003: Type B independence (implementation exposure).

The next step is drafting the paper using these three experiments
as the empirical foundation. No further experiments are needed for
the paper's core claims.
