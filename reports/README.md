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

## D-004 — Alternative Implementation Paths (v0.2.0)

**Status:** CLOSED (v0.2.0-alpha)
**Focus:** Does path-aware modeling break the v0.1.0 equality
Exposure(i) = Impact_B(i)?
**Sample:** 3 configurations (D004_A, D004_B, D004_C).

**Files:**
- [`d004_frozen.md`](d004_frozen.md)
- [`d004_summary.json`](d004_summary.json)

**Key finding:** Two configurations with identical Exposure (1.0) have
different Impact_B (1.0 vs 0.0) because of alternative implementation
paths. A component with an alternative path for KEM but not for SIG
still loses capability (AND semantics confirmed).

---

## D-005 — Total Implementation Failure: Model Boundary Analysis (v0.2.0)

**Status:** CLOSED (v0.2.0-alpha)
**Focus:** Boundaries of the total-failure assumption; shared
implementation across components with and without alternatives.
**Sample:** 3 configurations (D005_A, D005_B, D005_C).

**Files:**
- [`d005_frozen.md`](d005_frozen.md)
- [`d005_summary.json`](d005_summary.json)

**Key finding:** Under total failure of a shared implementation,
Exposure can remain 1.0 while Impact_B falls below 1.0, because some
components have complete alternatives and others do not. The AND
semantics across requirements is confirmed at the multi-requirement
level. The model does not represent partial implementation failure or
shared dependencies between implementations; these are documented
limits.

---

## D-006 — Shared Dependency Failure: Model Boundary Analysis (v0.2.0)

**Status:** CLOSED (v0.2.0-alpha, analytical experiment)
**Focus:** Limits of Apparent Implementation Resilience under shared
transitive dependencies.
**Sample:** 3 configurations (D006_A, D006_B, D006_C).

**Files:**
- [`d006_frozen.md`](d006_frozen.md)
- [`d006_summary.json`](d006_summary.json)

**Key finding:** The v0.2.0-alpha model treats implementation labels
as independent. When two implementations share a declared transitive
dependency, Apparent Implementation Resilience can disappear under
Dependency-Aware analysis. In D006_B, Impact_alpha = 0.0 while
Impact_shared = 1.0 (gap = 1.0). The gap is closed only when at
least one implementation path is genuinely independent (D006_C).
`Impact_shared` is an analytical estimate outside the released model.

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
