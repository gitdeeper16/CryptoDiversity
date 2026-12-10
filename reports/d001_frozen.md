# D-001 — FROZEN EXPERIMENTAL RECORD

Status: FROZEN
Date: 2026-12-10
Experiment: Baseline HHI/Impact on C1-C10
Tool version: 0.1.0
Taxonomy version: 0.1.0-draft (status: draft)

## Purpose

Establish the baseline behavior of the CryptoDiversity tool on the
10 synthetic configurations defined in docs/crypto_taxonomy.md §4.
This is the first experiment; every subsequent experiment will
assume D-001 as the ground truth for HHI and Impact on C1-C10.

## Configurations

| Config | Description | HHI | Impact |
|--------|-------------|-----|--------|
| C1 | Single LAT KEM | 1.0000 | LAT=1.0000 |
| C2 | Single LAT SIG | 1.0000 | LAT=1.0000 |
| C3 | Single COD KEM | 1.0000 | COD=1.0000 |
| C4 | Single component, ML-KEM + ML-DSA | 1.0000 | LAT=1.0000 |
| C5 | Single component, ML-KEM + FN-DSA | 1.0000 | LAT=1.0000 |
| C6 | 3 components, LAT+COD with substitute | 0.5556 | LAT=0.3333, COD=0.3333 |
| C7 | 3 components, LAT+HASH with substitute | 0.5556 | LAT=0.3333, HASH=0.3333 |
| C8 | 3 components, 3 families, no substitutes | 0.3333 | LAT=0.3333, COD=0.3333, HASH=0.3333 |
| C9 | Same as C8, shared build | 0.3333 | LAT=0.3333, COD=0.3333, HASH=0.3333 |
| C10 | Same as C8, independent builds | 0.3333 | LAT=0.3333, COD=0.3333, HASH=0.3333 |

## Key observations

1. **C4 and C5**: Two algorithms, one family. HHI unchanged from C1.
   Count != diversity. This is the baseline demonstration that
   "more algorithms" does not imply "more diversity".

2. **C6 and C7**: HHI = 5/9 ≈ 0.5556, but Impact for each family
   is only 1/3 ≈ 0.3333. The substitute reduces actual failure
   impact below the HHI. HHI ≠ Impact.

3. **C8**: Balanced 3-family distribution. HHI = Impact = 1/3 per
   family. The two metrics coincide when there are no substitutes
   and the distribution is symmetric.

4. **C9 and C10**: Type A metrics identical to C8. Type B metrics
   differ (C9 shared build, C10 independent builds) — but Type B
   is not the focus of D-001.

## Files

- reports/d001_baseline.json   -- full reports for C1-C10
- reports/d001_summary.json    -- summary table (config, hhi, status)
- scripts/run_d001_baseline.py -- experiment script

## Measurement

- Tool: cryptodiversity 0.1.0
- Taxonomy: 0.1.0-draft
- All 10 configs pass validation
- All HHI and Impact values match the ground truth defined in
  docs/crypto_taxonomy.md §4
- pytest suite: 113/113 PASSED

## Limits

- Synthetic configurations only. No real institutional data.
- Only families LAT, COD, HASH.
- Only 10 configurations; no scaling to larger N.
- Type B not exercised in D-001 beyond its appearance in C9/C10.

## Next

D-002: HHI vs Impact on C6 (the critical case). D-001 establishes
that the two metrics differ on C6; D-002 will examine this
difference in detail (varying substitute counts, mixing).
