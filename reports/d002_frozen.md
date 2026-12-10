# D-002 — FROZEN EXPERIMENTAL RECORD

Status: FROZEN
Date: 2026-12-10
Experiment: HHI vs Functional Resilience under Substitute Diversity
Tool version: 0.1.0
Taxonomy version: 0.1.0-draft (status: draft)

## Purpose

Test whether HHI can remain constant while Impact changes, when
substitutes in a component vary in family (not in count). This
tests the conceptual independence of HHI (mathematical
concentration) and Impact (functional resilience).

## Design

Four configurations derived from C6. All keep primary_family
unchanged (A=LAT, B=COD, C=LAT). Only component C's substitutes
vary in family:

| Config | C's primary | C's substitutes | Family of substitutes |
|--------|-------------|-----------------|------------------------|
| C6_0   | ML-KEM      | (none)          | —                      |
| C6_1   | ML-KEM      | HQC             | COD                    |
| C6_2   | ML-KEM      | Classic McEliece| COD                    |
| C6_3   | ML-KEM      | HQC + McEliece  | COD (both)             |

## Results

| Config | HHI    | Impact(LAT) | Impact(COD) | C capable under LAT |
|--------|--------|-------------|-------------|---------------------|
| C6_0   | 0.5556 | 0.6667      | 0.3333      | False               |
| C6_1   | 0.5556 | 0.3333      | 0.3333      | True                |
| C6_2   | 0.5556 | 0.3333      | 0.3333      | True                |
| C6_3   | 0.5556 | 0.3333      | 0.3333      | True                |

## Verification

- HHI constant across all four configs: True
- Impact(LAT) matches expected values: True
- C6_1 == C6_2 == C6_3 in Impact: True
- C6_0 != C6_1 in Impact: True
- C capable under LAT: False (C6_0) -> True (C6_1)

## Key findings

1. **HHI is insensitive to substitutes.** All four configs have
   HHI = 5/9 because primary_family is unchanged.

2. **Impact is sensitive to substitute family.** Adding ONE
   substitute from a different family (COD) reduces Impact(LAT)
   from 0.667 to 0.333. Adding a SECOND substitute from the SAME
   family (C6_3) does not change Impact.

3. **The driver is cross-family coverage, not substitute count.**
   C6_1, C6_2, and C6_3 all have identical Impact despite
   different substitute counts. What matters is that at least one
   substitute belongs to a different family.

4. **C6_0 vs C6_1 is the decisive comparison.** The only
   structural difference is the presence of one COD substitute on
   C. HHI unchanged; Impact changes; C's capability under LAT
   failure flips from False to True.

## Scientific interpretation

The experiment demonstrates that HHI (Primary-Family
Concentration) is a structural metric that does not capture
functional resilience. Two configurations can have identical HHI
yet differ substantially in Impact. The distinction is not
cosmetic: it corresponds to whether a component has at least one
path outside a given family.

## Limits

- Only HHI, Impact, and capability are measured.
- Only families LAT and COD are involved; HASH is not exercised.
- Only one component (C) is varied; A and B are fixed.
- The experiment does not measure:
  - number of independent paths (only presence/absence of one);
  - quality or independence of substitute implementations;
  - performance or size of substitutes.

These are open questions for future experiments (D-003+).

## Files

- reports/d002_baseline.json
- reports/d002_summary.json
- scripts/run_d002_resilience.py
- tests/fixtures/configs/C6_0.json ... C6_3.json

## Next

D-003: Type B isolation (Exposure vs Impact). D-002 focuses on
Type A (mathematical family). D-003 will isolate Type B
(implementation dependency).
