# CryptoDiversity v0.4.0 — Dependency Correlation Specification

**Version:** 0.4.0
**Status:** Draft
**Date:** 2026-12-11
**DOI (this version):** 10.5281/zenodo.25082790
**Builds on:** v0.3.0 (Dependency Uncertainty, DOI 10.5281/zenodo.25081572)

---

## 1. Motivation

v0.1.0 measured diversity along two axes: mathematical family (Type A) and
implementation (Type B). v0.2.0-alpha added alternative implementation paths.
v0.2.0-beta made metrics dependency-aware. v0.3.0 bounded the impact of
*possible* dependencies via `Impact_min` and `Impact_max`.

Across all these versions, one modeling assumption remained fixed: **dependencies
are treated as independent failure units**. A failure of dependency `d1` does not
imply a failure of dependency `d2`, even when both are deployed in the same
infrastructure, resolved from the same build system, or shipped in the same
container image.

That assumption is convenient. It is also frequently false. Two dependencies
that appear independent in a configuration can fail together because they share
a common cause — a single runtime, a single package registry, a single cloud
region, a single kernel bug, a single upstream maintainer.

v0.3.0 quantified the impact of *not knowing whether* a dependency exists.
v0.4.0 quantifies the impact of *knowing that several dependencies fail together*.

---

## 2. Research question

> **Can dependency correlation reveal resilience losses that remain hidden when
> dependencies are modeled as independent failure units?**

Equivalently: does the assumption of independent failure units under-estimate the
true impact of a shared failure event?

The answer is yes, and v0.4.0 makes the gap **computable** rather than merely
asserted.

---

## 3. Definitions

### 3.1 Correlation group

A **correlation group** is a named set of dependencies declared by the analyst
to share a single modeled failure event:

```json
"correlation_groups": {
  "<group_name>": ["<dep_1>", "<dep_2>", "..."]
}
```

Semantic constraint (critical):

Membership in a correlation group does not assert statistical correlation,
identical implementation, co-occurrence probability, or causal relationship.
It asserts a single declared shared failure unit: if the group fails, all
its member dependencies are modeled as failing simultaneously.

This is the only interpretation used in v0.4.0. No probability, no coefficient,
no inference.

3.2 Scope constraint

In v0.4.0:

· Each dependency may belong to at most one correlation group.
· Groups may not reference other groups. Group members are dependency names only.
· A dependency not listed in any group is treated as failing independently
  (same semantics as v0.1.0–v0.3.0).

These constraints are fixed by the schema and enforced by validation. Relaxing
them is explicitly reserved for a later version.

3.3 Capability under a failure set

Capable(c) retains the meaning established across v0.2.0–v0.3.0: component c
can satisfy all its requirements through its declared primary algorithms or
substitutes, given the failure set in question. v0.4.0 does not redefine
Capable. It extends the domain over which it is evaluated.

Define:

· Capable(c, g) — component c is capable after all dependencies in group g
  fail simultaneously.
· Capable(c, G) — component c is capable after all dependencies in every
  group in the set G fail simultaneously.

3.4 Impact of a single correlation group

For a correlation group g and a configuration with N components:

```
Impact_corr(g) = |{ c : not Capable(c, g) }| / N
```

Interpretation: the fraction of components that become incapable when group g
fails as a unit.

3.5 Impact of a simultaneous multi-group failure

For a set of correlation groups G:

```
Impact_corr(G) = |{ c : not Capable(c, G) }| / N
```

Interpretation: the fraction of components that become incapable when all groups
in G fail simultaneously.

3.6 Maximum individual impact

```
Impact_corr_max = max_{g in Groups} Impact_corr(g)
```

Interpretation: the worst-case impact from any single declared shared failure unit.

---

4. What the report contains

The v0.4.0 report exposes three distinct quantities. They are not
interchangeable, and none reduces to the others.

Quantity Symbol Meaning
Per-group impact Impact_corr(g) for each g Impact of each declared shared failure unit, taken alone
Maximum individual impact Impact_corr_max Largest single-group impact
Combined impact Impact_corr(G) where G is the full set of declared groups Impact of all declared groups failing simultaneously

Two rules govern reporting:

1. Impact_corr_max does not replace the per-group values; both are shown.
2. Impact_corr(G) is not assumed to equal the sum (or any simple
   aggregate) of per-group impacts. Components may be affected by more than one
   group; the combined value is computed directly from Capable(c, G).

---

5. Configuration schema (delta from v0.3.0)

Add one top-level field to Configuration:

```json
{
  "correlation_groups": {
    "<string>": ["<dependency_name>", "..."]
  }
}
```

· Optional. Absence means no correlation is declared; behavior is identical
  to v0.3.0.
· Empty object {} is allowed and equivalent to absence.
· Group names must be non-empty strings, unique across the configuration.
· Group members must be non-empty strings referencing dependencies that
  appear in at least one implementations[*].dependencies list.
· No dependency may appear in more than one group (v0.4.0 restriction).

All other fields from v0.3.0 remain unchanged.

---

6. Validation (error codes)

v0.4.0 adds three validation error codes.

Code Trigger
E40_CORRELATION_GROUP_EMPTY A group is declared with an empty member list
E41_CORRELATION_GROUP_UNKNOWN_DEP A group member does not appear in any implementations[*].dependencies list
E42_CORRELATION_GROUP_OVERLAP The same dependency appears in two different groups

Note on E43 (self-reference): not introduced. The schema does not allow
groups to reference other groups, and group members are dependency names only.
No structure in v0.4.0 can produce a self-referential group, so no validation
code is added. This is intentional: we do not add checks for states the schema
cannot represent.

All existing v0.1.0–v0.3.0 codes remain in force.

---

7. Metrics (unchanged + new)

7.1 Unchanged

· HHI (Type A concentration)
· Impact(f) (Type A consequence per family)
· Exposure, ImplImpact (Type B)
· Impact_B+ (dependency-aware, v0.2.0-beta)
· Impact_min(d), Impact_max(d) (uncertainty bounds, v0.3.0)

None of these are redefined. v0.4.0 only adds to the metric surface.

7.2 New

· Impact_corr(g) for each declared group
· Impact_corr_max
· Impact_corr(G) for the full set of declared groups

All three are deterministic and computable from the configuration alone.

---

8. Semantics of Capable under correlation

Capable(c, g) and Capable(c, G) do not change the definition of Capable;
they change the set of dependencies considered failed. The path model
introduced in v0.2.0-beta and bounded in v0.3.0 is preserved exactly.

Concretely:

1. The primary/substitute path resolution is unchanged.
2. Uncertainty bounds (Impact_min / Impact_max) are unchanged.
3. Correlation only expands the failure set before Capable is evaluated:
   · For Capable(c, g): all dependencies in g are treated as failed.
   · For Capable(c, G): all dependencies in every group in G are treated as
     failed.

No new algorithm is introduced. The existing capability evaluation is reused
with a larger failure set.

---

9. V4-01 experiment

9.1 Design

Two configurations, A and B, identical in every field except for the
presence of correlation_groups.

```json
// A — independent
{
  "implementations": {
    "Lib-A": { "dependencies": ["runtime-A"] },
    "Lib-B": { "dependencies": ["runtime-B"] }
  }
}

// B — correlated
{
  "implementations": {
    "Lib-A": { "dependencies": ["runtime-A"] },
    "Lib-B": { "dependencies": ["runtime-B"] }
  },
  "correlation_groups": {
    "shared-runtime": ["runtime-A", "runtime-B"]
  }
}
```

9.2 Expected results

Measurement A (independent) B (correlated)
Failure of runtime-A alone 0.5 —
Failure of runtime-B alone 0.5 —
Failure of shared-runtime group — 1.0

9.3 What the experiment demonstrates

In configuration A, the worst single-dependency failure disables 0.5 of
components. A reader using only the independent-failure model would conclude
that 0.5 is the maximum possible impact from a single failure event.

In configuration B, the same two dependencies now form a declared shared
failure unit. Failure of that unit disables 1.0 of components. The independent
model's upper bound (0.5) is not the true upper bound; the correlated
model's upper bound (1.0) is.

The gap between 0.5 and 1.0 is the resilience loss hidden by independent
modeling. It is computable. It is not merely asserted.

9.4 What the experiment does not demonstrate

· It does not show that runtime-A and runtime-B are statistically
  correlated.
· It does not estimate any probability of co-failure.
· It does not claim that the correlation group is true; it shows what follows
  if the analyst declares it.
· It does not discover correlation. It measures the consequence of a
  user-declared shared failure unit.

---

10. Non-claims

v0.4.0 explicitly does not claim:

1. No statistical correlation. correlation_groups does not encode,
   estimate, or assert any statistical correlation coefficient.
2. No co-failure probability. The model is deterministic. No probability of
   simultaneous failure is claimed, estimated, or required.
3. No identical-implementation claim. Members of a group are not asserted
   to be the same library, the same version, or the same artifact.
4. No independence claim outside groups. Dependencies not listed in a group
   are not asserted to be statistically independent. They are simply modeled as
   failing independently, as in v0.1.0–v0.3.0.
5. No dependency discovery. Correlation groups are declared by the analyst.
   The tool does not discover shared failure units.
6. No causal analysis. The model does not identify causes. It models
   declared shared failure events.

---

11. Relationship to v0.3.0

v0.4.0 is additive. It does not modify or replace any v0.3.0 behavior.

· If correlation_groups is absent or empty, every v0.3.0 metric — including
  Impact_min, Impact_max, and UncertaintyBounds — is reproduced exactly.
· A v0.3.0 configuration with no correlation_groups field is a valid v0.4.0
  configuration.
· All v0.1.0–v0.3.0 tests must continue to pass, unchanged.

The v0.3.0 line of reasoning — bounded uncertainty — remains available. v0.4.0
adds a second, orthogonal line: declared shared failure.

---

12. Open questions (deferred to later versions)

The following are explicitly out of scope for v0.4.0 and reserved for later:

· Pairwise correlation coefficients (Option B in the design discussion).
· Overlapping correlation groups.
· Nested groups (groups containing groups).
· Probabilistic shared failure.
· Discovery of correlation groups from observed data.
· Correlation across time (temporal correlation).

None of these are required for the v0.4.0 research question, and each would
require data or assumptions not available at the time of writing.

---

13. Deliverables map

Phase Deliverable
V4-01 This specification
V4-02 Configuration.correlation_groups, validation codes E40–E42
V4-03 Impact_corr(g), Impact_corr_max, Impact_corr(G) in metrics
V4-04 Report.correlation block, --with-correlation CLI flag
V4-05 V4-01 experiment (A vs B), JSON records
V4-06 Paper, tag v0.4.0, GitHub release, Zenodo, PyPI

---

14. Summary

v0.4.0 asks a precise question: does treating dependencies as independent
failure units under-estimate resilience loss?

It answers it with a deterministic, computable, verifiable construct:
declared correlation groups. The construct makes no probabilistic claim and
requires no unavailable data. It extends the failure set over which the existing
Capable predicate is evaluated. The resulting gap — between independent
upper bound and correlated upper bound — is the phenomenon the release measures.

The release is additive. It preserves every prior metric and every prior test.
It adds one schema field, three validation codes, three metric values, and one
experiment.
