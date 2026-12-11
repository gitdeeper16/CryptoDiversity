# D-004 — Alternative Implementation Paths (Frozen Record)

**Experiment:** D-004
**Focus:** Path-aware implementation resilience
**Status:** CLOSED (v0.2.0-alpha)
**Date:** 2026-12-10
**Version:** cryptodiversity 0.2.0-alpha

---

## Hypothesis

Two configurations with identical Implementation Exposure can have
different Implementation Failure Impact (Impact_B), because their
alternative implementation paths differ.

In v0.1.0, Exposure(i) = Impact_B(i) by construction. D-004 tests
whether the v0.2.0 path-aware model breaks this equality.

---

## Configurations

| Config | Implementation paths | Description |
|--------|----------------------|-------------|
| D004_A | 1 path (Lib-A) | Single implementation, no alternative |
| D004_B | 2 paths (Lib-A, Lib-B) | Two implementation paths for the same requirement |
| D004_C | KEM: 2 paths; SIG: 1 path | Alternative for KEM only; SIG has no alternative |

All three configurations have a single component (A) with the same
primary family (LAT). They differ only in their implementation paths.

---

## Results

| Config | Exposure(Lib-A) | Impact_B(Lib-A) | Resilience(Lib-A) |
|--------|:---------------:|:---------------:|:-----------------:|
| D004_A | 1.0 | 1.0 | 0.0 |
| D004_B | 1.0 | 0.0 | 1.0 |
| D004_C | 1.0 | 1.0 | 0.0 |

Values verified against `reports/d004_summary.json`.

---

## Evidence

### Comparison A vs B (the core finding)

D004_A and D004_B have **identical Exposure** (1.0): in both, the
component depends on Lib-A. Their **Impact_B differs** (1.0 vs 0.0):
in D004_A, failure of Lib-A removes all capability; in D004_B, the
component can continue through Lib-B.

This is the first experimental demonstration that Exposure and
Impact_B are not the same quantity when alternative implementation
paths are modeled.

### AND validation (D004_C)

D004_C has an alternative path for KEM (Lib-B) but not for SIG.
The component therefore loses capability when Lib-A fails
(Impact_B = 1.0), despite KEM having a fallback.

This confirms the AND semantics of `Capable_B`: a component is
capable under failure of implementation i if and only if **every**
requirement has at least one path outside i. A fallback for one
requirement is not sufficient.

---

## Invariants verified

- `Impact_B(i) ≤ Exposure(i)` for every implementation in every
  configuration (checked: 1.0 ≤ 1.0, 0.0 ≤ 1.0).
- `R(i) = 1 − Impact_B(i)` (checked: 1.0 = 1.0 − 0.0, 0.0 = 1.0 − 1.0).
- v0.1.0 degeneracy: D004_A (single path) satisfies
  Exposure = Impact_B.

---

## Scope

The results demonstrate the behavior of the model on the tested
configurations. They do not establish:

- **Security independence** between libraries. Two distinct
  implementation labels (Lib-A, Lib-B) are treated as independent
  for the purposes of `Capable_B`. This is a modeling assumption,
  not a security claim.
- **Shared dependency absence.** Lib-A and Lib-B may share
  transitive dependencies that the model does not represent.
  Modeling shared dependencies is deferred to D-006.
- **Partial failure behavior.** v0.2.0 assumes total failure of an
  implementation. Partial failures are deferred to D-005.
- **Generalization** beyond the tested configurations.

---

## Reproduction

```bash
PYTHONPATH=src python3 scripts/run_d004_impl_paths.py
```

Output is deterministic and matches reports/d004_summary.json
exactly.

---

References

· reports/d004_summary.json — frozen numerical results.
· scripts/run_d004_impl_paths.py — reproduction script.
· tests/fixtures/configs/v0.2.0/d004_*.json — configurations.
· docs/v0.2.0/implementation_paths_spec.md — model specification.

---

© 2026 Samir Baladi · Ronin Institute / Rite of Renaissance
