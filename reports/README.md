# Reports — Frozen Experimental Records

This directory holds the frozen records for the three experiments of
CryptoDiversity v0.1.0. The experimental series **D-001 .. D-003 is CLOSED**.

Each experiment has three files:

| File | Purpose |
|---|---|
| `dXXX_frozen.md` | Human-readable frozen record (scope, method, results, limits). |
| `dXXX_baseline.json` | Raw per-configuration output. |
| `dXXX_summary.json` | Aggregated summary used by the figures. |

---

## D-001 — Baseline HHI/Impact on C1–C10

**Status:** CLOSED
**Focus:** Does counting deployed algorithms capture diversity?
**Sample:** 10 synthetic configurations (C1–C10).

**Files:**
- [`d001_frozen.md`](d001_frozen.md)
- [`d001_baseline.json`](d001_baseline.json)
- [`d001_summary.json`](d001_summary.json)

**Key finding:** C4 and C5 each use 2 algorithms from 1 family and yield
the same HHI as a single-algorithm configuration. Count != diversity.

---

## D-002 — Functional Resilience (C6 variants)

**Status:** CLOSED
**Focus:** How Impact(LAT) changes as cross-family substitutes are added.
**Sample:** 4 configurations (C6_0, C6_1, C6_2, C6_3).

**Files:**
- [`d002_frozen.md`](d002_frozen.md)
- [`d002_baseline.json`](d002_baseline.json)
- [`d002_summary.json`](d002_summary.json)

**Key finding:** HHI remains constant (0.556) across all four variants.
Impact(LAT) drops from 0.667 to 0.333 with one cross-family (COD)
substitute. A second substitute from the same family (C6_3) does not
change Impact. Substitute family matters, not count.

---

## D-003 — Type B Isolation (C8, C9, C10, C9_var)

**Status:** CLOSED
**Focus:** Is implementation concentration (Type B) independent of
family concentration (Type A)?
**Sample:** 4 configurations (C8, C9, C10, C9_var).

**Files:**
- [`d003_frozen.md`](d003_frozen.md)
- [`d003_baseline.json`](d003_baseline.json)
- [`d003_summary.json`](d003_summary.json)

**Key finding:** Type A is identical across all four configurations
(HHI = 0.333). Type B varies from 0.333 (three independent builds) to
1.000 (one shared build). The two axes are structurally independent.

---

## Generalization limits

All results in this directory apply **only** to the 18 synthetic
configurations listed above. They do not generalize beyond their stated
scenarios. In particular:

- No real institutional data was used.
- Exposure == Impact in v0.1.0 by construction (no alternative
  implementation paths are modeled).
- Type B is measured at `whole_library` granularity only.
- The taxonomy is broad-family level; subtypes (e.g. Module-LWE vs NTRU)
  are documented but not separated in the metrics.

These limits are the same as those declared in the top-level
[`README.md`](../README.md#threats-to-validity) and in the
pre-registration (AsPredicted #330,842).

---

## Open questions (not commitments)

The following are open research opportunities, **not** commitments to
reopen D-001 .. D-003:

- Real institutional data.
- Alternative implementation paths (Exposure != Impact).
- Algorithm-to-module mapping.
- Subtype-level taxonomy.
- Scaling beyond N = 18.

---

© 2026 Samir Baladi · Ronin Institute / Rite of Renaissance
DOI: 10.5281/zenodo.25034665 · AsPredicted #330,842
