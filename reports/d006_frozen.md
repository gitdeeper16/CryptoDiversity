# D-006 — Shared Dependency Failure: Model Boundary Analysis (Frozen Record)

**Experiment:** D-006
**Focus:** Limits of Apparent Implementation Resilience under shared
transitive dependencies
**Status:** CLOSED (v0.2.0-alpha, analytical experiment)
**Date:** 2026-12-10
**Version:** cryptodiversity 0.2.0-alpha

---

## Terminology

Two terms are used throughout this record.

- **Apparent Implementation Resilience**: the resilience reported by
  the v0.2.0-alpha model. It treats implementation labels as
  independent and computes Impact_B on that basis.
- **Dependency-Aware Resilience**: an analytical estimate that takes a
  declared shared transitive dependency into account, computed outside
  the model.

D-006 measures the gap between the two. It does not add
Dependency-Aware Resilience to the engine.

---

## Hypothesis

Multiple implementation paths do not guarantee resilience if the
implementations share a single transitive dependency that can fail.

More precisely: the v0.2.0-alpha model can report Apparent
Implementation Resilience that disappears under
Dependency-Aware analysis, when two or more "distinct" implementations
depend on the same failed dependency.

---

## Configurations

All three configurations have a single component (A) with one
requirement (`kem`) and the same algorithm (ML-KEM). They differ only
in their implementation paths and in the declared shared dependencies.

| Config | Implementation paths | Shared dependency declaration |
|--------|----------------------|-------------------------------|
| D006_A | Lib-A, Lib-B | none |
| D006_B | Lib-A, Lib-B | common-crypto-core: [Lib-A, Lib-B] |
| D006_C | Lib-A, Lib-B, Lib-C | common-crypto-core: [Lib-A, Lib-B] (Lib-C independent) |

The shared dependency declaration is part of the **analysis
scenario**, not the configuration schema. The configuration files
themselves are identical to what the model consumes.

---

## Results

| Config | Exposure(Lib-A) | Impact_alpha(Lib-A) | Failed dep | Impact_shared | Gap |
|--------|:---------------:|:-------------------:|------------|:-------------:|:---:|
| D006_A | 1.0 | 0.0 | — | 0.0 (no dependency) | 0.0 |
| D006_B | 1.0 | 0.0 | common-crypto-core | 1.0 | 1.0 |
| D006_C | 1.0 | 0.0 | common-crypto-core | 0.0 | 0.0 |

Values verified against `reports/d006_summary.json`.

The Gap column is `Impact_shared − Impact_alpha` when a dependency is
declared, and 0.0 otherwise.

---

## Evidence

### D006_A — baseline (independent implementations)

Lib-A and Lib-B are treated as independent. Failure of Lib-A leaves
Lib-B available; the model reports Impact_alpha = 0.0. There is no
shared dependency, so Impact_shared = 0.0. The two views agree.

### D006_B — core case (shared dependency)

Lib-A and Lib-B share the `common-crypto-core` dependency. The model
reports Impact_alpha = 0.0: it sees Lib-B as an independent fallback.

Under Dependency-Aware analysis, failure of `common-crypto-core`
removes **both** Lib-A and Lib-B. The component loses capability;
Impact_shared = 1.0.

The gap is 1.0: Impact moves from 0.0 (Apparent Implementation
Resilience) to 1.0 (Dependency-Aware analysis).

This is the central D-006 result. It shows that the model can report
Apparent Implementation Resilience that is not preserved when a
shared dependency fails.

### D006_C — third independent path

Lib-A and Lib-B share `common-crypto-core`; Lib-C is independent.

Under Dependency-Aware analysis, failure of `common-crypto-core`
removes Lib-A and Lib-B, but Lib-C remains. The component keeps
capability; Impact_shared = 0.0.

This shows that Dependency-Aware Resilience requires at least one
implementation path whose failure domain is genuinely separate. Adding
more implementations that share a dependency does not extend it.

---

## Model boundary

The v0.2.0-alpha model treats implementation labels as independent
failure domains. It does not represent transitive dependencies between
implementations. The consequence is a documented limit:

- Apparent Implementation Resilience can be reported even when the
  implementation paths that produce it share a dependency.
- Dependency-Aware Resilience, as computed in this script, is not part
  of the model.

D-006 does not modify the model. It measures this boundary.

---

## Gap analysis summary

| Config | Impact_alpha | Impact_shared | Gap |
|--------|:------------:|:-------------:|:---:|
| D006_A | 0.0 | 0.0 | 0.0 |
| D006_B | 0.0 | 1.0 | 1.0 |
| D006_C | 0.0 | 0.0 | 0.0 |

The gap is 1.0 in D006_B. In D006_C, the presence of one
genuinely independent implementation path (Lib-C) keeps both Impact
values at 0.0.

---

## Scope

- The results apply only to the tested configurations and the declared
  scenarios.
- `Impact_shared` is an **analytical estimate** produced by the
  reproduction script, outside the v0.2.0-alpha engine. It is not a
  metric in the released version.
- The scenario descriptions do not assert how shared dependencies
  arise in real deployments. They assert only that, when declared, a
  shared failure can change the estimate.
- The results do not establish security independence between
  implementations that do not share a declared dependency. Absence of
  a declared dependency is not evidence of absence.
- The results do not generalize beyond the tested configurations.

---

## Reproduction

```bash
PYTHONPATH=src python3 scripts/run_d006_shared_deps.py
```

The shared-dependency declaration is part of the script, not of any
configuration file. Output is deterministic and matches
reports/d006_summary.json exactly.

---

Position in the experimental series

With D-006, the v0.2.0-alpha experiment series is complete:

· D-004: Exposure ≠ Impact_B when implementation paths differ.
· D-005: shared implementation failure across components with and
  without alternatives (total failure assumption).
· D-006: limits of Apparent Implementation Resilience when
  implementations share a dependency.

The boundary of the alpha model is now documented on all three
fronts. Whether shared dependencies should become a first-class
concern of the model is a question for v0.2.0-beta, not for the alpha.

---

References

· reports/d006_summary.json — frozen numerical results.
· scripts/run_d006_shared_deps.py — reproduction script.
· tests/fixtures/configs/v0.2.0/d006_*.json — configurations.
· docs/v0.2.0/implementation_paths_spec.md — model specification.
· reports/d004_frozen.md, reports/d005_frozen.md — previous
  experiments.

---

© 2026 Samir Baladi · Ronin Institute / Rite of Renaissance
