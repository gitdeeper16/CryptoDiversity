# D-005 — Total Implementation Failure: Model Boundary Analysis (Frozen Record)

**Experiment:** D-005
**Focus:** Boundaries of the total-failure assumption in v0.2.0
**Status:** CLOSED (v0.2.0-alpha)
**Date:** 2026-12-10
**Version:** cryptodiversity 0.2.0-alpha

---

## Hypothesis

Under total implementation failure (the v0.2.0 assumption), two
configurations can have the same Implementation Exposure and different
Implementation Failure Impact (Impact_B), when some components have
complete implementation alternatives and others do not.

More precisely:

- Exposure(i) counts components that depend on `i`.
- Impact_B(i) counts components that lose at least one required
  capability if `i` fails.
- Therefore `Impact_B(i) ≤ Exposure(i)`, with equality only when every
  dependent component loses a required capability.

D-005 tests this boundary. It does **not** test partial failure. The
model does not represent partial failure, and D-005 does not add it.

---

## Configurations

| Config | N | Shared impl | Alternatives | Description |
|--------|---|-------------|--------------|-------------|
| D005_A | 2 | Lib-A | none | Reference: two components, no alternatives |
| D005_B | 3 | Lib-A | A→Lib-B (kem), C→Lib-C (sig) | Shared implementation; some survive |
| D005_C | 1 | Lib-A | kem→Lib-B; sig none | One requirement without alternative |

All three cases assume **total** failure of Lib-A: every path through
Lib-A becomes unavailable.

---

## Results

| Config | N | Exposure(Lib-A) | Impact_B(Lib-A) | Resilience(Lib-A) | Incapable |
|--------|---|:---------------:|:---------------:|:-----------------:|-----------|
| D005_A | 2 | 1.000 | 1.000 | 0.000 | A, B |
| D005_B | 3 | 1.000 | 0.333 | 0.667 | B |
| D005_C | 1 | 1.000 | 1.000 | 0.000 | A |

Values verified against `reports/d005_summary.json`.

---

## Evidence

### D005_A — reference case (Exposure == Impact_B)

Both A and B depend on Lib-A and have no alternatives. Total failure of
Lib-A removes all capability from both. Exposure = Impact_B = 1.0.

This is the v0.2.0 degeneracy when no alternatives exist. It matches
D-004_A.

### D005_B — core case (Impact_B < Exposure)

All three components (A, B, C) depend on Lib-A, so Exposure(Lib-A) = 1.0.

- A has an alternative path (Lib-B) for `kem` → survives.
- B has no alternative path → loses capability.
- C has an alternative path (Lib-C) for `sig` → survives.

Therefore Impact_B(Lib-A) = 1/3 ≈ 0.333.

This is the central D-005 result: a shared implementation can affect
only a subset of the components that depend on it, when the other
components have complete alternatives.

### D005_C — AND across requirements

One component (A) has two requirements: `kem` (alternative Lib-B) and
`sig` (no alternative). Total failure of Lib-A leaves `kem` satisfied
through Lib-B but removes `sig`.

By the AND semantics of `Capable_B`, A loses capability. Impact_B = 1.0.

This does not re-prove D-004_C; it confirms that the AND rule holds
when implementation failure is applied at a larger scope (a component
with two requirements and a shared implementation). It documents the
boundary: a component must have an alternative for **every** requirement
to remain capable.

---

## Model boundary

The following are outside the model in v0.2.0 and are **not** addressed
by D-005:

1. **Partial implementation failure.** The model represents failure of
   an implementation as total. A scenario in which an implementation
   loses some functions but retains others is not representable and is
   not tested here.
2. **Shared dependencies between implementations.** Two implementation
   labels (Lib-A, Lib-B) are treated as independent for the purposes of
   `Capable_B`. If they share a transitive dependency, the model does
   not represent it. This is deferred to D-006.
3. **Sub-requirement capability.** A requirement is treated as
   satisfied or not; partial satisfaction of a requirement is not
   modeled.

These are documented limits, not experimental shortcomings.

---

## Scope

- Results apply to the three tested configurations only.
- Results demonstrate the behavior of the model under total
  implementation failure.
- Results do **not** establish security independence between
  implementations.
- Results do **not** establish that shared dependencies are absent.
- Results do **not** generalize beyond the tested configurations.

---

## Reproduction

```bash
PYTHONPATH=src python3 scripts/run_d005_total_failure.py
```

Output is deterministic and matches reports/d005_summary.json
exactly.

---

References

· reports/d005_summary.json — frozen numerical results.
· scripts/run_d005_total_failure.py — reproduction script.
· tests/fixtures/configs/v0.2.0/d005_*.json — configurations.
· docs/v0.2.0/implementation_paths_spec.md — model specification.
· reports/d004_frozen.md — previous experiment (path-aware
  Exposure ≠ Impact_B).

---

© 2026 Samir Baladi · Ronin Institute / Rite of Renaissance
