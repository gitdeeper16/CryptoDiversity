# CryptoDiversity v0.5.0 — Overlapping Dependency Correlation Specification

**Version:** 0.5.0
**Status:** Draft
**Date:** 2026-12-11
**DOI (this version):** 10.5281/zenodo.XXXXXXX (to be reserved)
**Builds on:** v0.4.0 (Dependency Correlation, DOI 10.5281/zenodo.25082790)

---

## 1. Motivation

v0.4.0 introduced **dependency correlation**: declared shared failure units
that cannot be represented by independent modeling. It enforced a scope
constraint: no dependency may belong to more than one correlation group.
The validation code `E42_CORRELATION_GROUP_OVERLAP` rejected any such
configuration.

That constraint is convenient but not always faithful. Two shared failure
units may overlap. A runtime may belong to a "runtime-stack" failure unit
and to a "provider-stack" failure unit at the same time. v0.4.0 cannot
represent this situation. v0.5.0 can.

v0.4.0 asked: *does correlation matter?*
v0.5.0 asks: *does allowing overlap add representational power?*

---

## 2. Research question

> **Can overlapping shared failure units reveal additional resilience losses
> that cannot be represented by disjoint dependency correlation groups?**

Equivalently: does the set of correlation groups partition the space of
representable shared failure events, or does it under-represent it?

The answer, in v0.5.0, is: overlap adds representation, and the addition is
computable.

---

## 3. Definitions

### 3.1 Correlation group (unchanged from v0.4.0)

A **correlation group** is a named set of dependencies declared to share a
single modeled failure event.

Membership does **not** assert:

- statistical correlation,
- identical implementation,
- co-occurrence probability,
- causal relationship.

Membership **does** assert: if the group fails, all its members fail
simultaneously.

### 3.2 Scope (changed from v0.4.0)

In v0.5.0:

- Each dependency may belong to **one or more** correlation groups.
- Groups still may not reference other groups. Members are dependency
  names only.
- Dependencies outside any group are modeled as failing independently.

The single-group restriction from v0.4.0 (`E42`) is **removed**.

### 3.3 No transitive failure propagation (critical)

> **Failure of a group `g` disables only the dependencies that are members
> of `g`. It does not propagate to dependencies that happen to share
> membership with `g` in other groups. There is no transitive closure.**

Concretely, if:

```json
"correlation_groups": {
  "runtime-stack": ["runtime-A", "runtime-B"],
  "provider-stack": ["runtime-B", "provider-C"]
}
```

Then:

Scenario Disabled dependencies Not disabled
runtime-stack alone fails runtime-A, runtime-B provider-C
provider-stack alone fails runtime-B, provider-C runtime-A
Both groups fail simultaneously runtime-A, runtime-B, provider-C —

The failure of runtime-stack does not automatically fail
provider-stack, even though they share runtime-B.

3.4 Capability under a failure set (unchanged)

Capable(c) retains its v0.2.0–v0.4.0 definition. v0.5.0 does not redefine
it. Only the failure sets that can be represented are extended.

3.5 Impact of a single correlation group (unchanged)

For a correlation group g and a configuration with N components:

```
Impact_corr(g) = |{ c : not Capable(c, g) }| / N
```

Interpretation: fraction of components incapable when g fails as a unit.

3.6 Maximum individual impact (unchanged)

```
Impact_corr_max = max_{g in Groups} Impact_corr(g)
```

3.7 Impact of simultaneous multi-group failure (clarified)

For a set of correlation groups G:

```
D_G = union_{g in G} Members(g)

Impact_corr(G) = |{ c : not Capable(c, D_G) }| / N
```

Key property: Each dependency appears once in the union. If two
groups share a member, the union does not double-count it. This preserves
the v0.4.0 formula; v0.5.0 only clarifies its behavior in the presence of
overlap.

---

4. What the report contains

The v0.5.0 report contains the same three quantities as v0.4.0. None
changes meaning.

Quantity Symbol Meaning
Per-group impact Impact_corr(g) Each group alone
Maximum individual impact Impact_corr_max Worst single-group
Combined impact Impact_corr(G) All groups simultaneous (union)

New in v0.5.0: groups may share dependencies. The three quantities are
still computed the same way; only the representable inputs have widened.

---

5. Configuration schema (delta from v0.4.0)

No schema change. correlation_groups remains:

```json
"correlation_groups": {
  "<group_name>": ["<dep_1>", "<dep_2>", "..."]
}
```

The v0.4.0 restriction ("no dependency in more than one group") is lifted
by removing the corresponding validation check. The field itself is
unchanged.

---

6. Validation (delta from v0.4.0)

6.1 Removed

· E42_CORRELATION_GROUP_OVERLAP — removed. Overlap is now legal.

6.2 Retained

· E40_CORRELATION_GROUP_EMPTY — unchanged.
· E41_CORRELATION_GROUP_UNKNOWN_DEP — unchanged.

6.3 New

None. v0.5.0 adds no new error codes. It only removes one.

6.4 Consequences for prior tests

Any v0.4.0 test that asserted E42_CORRELATION_GROUP_OVERLAP must be
updated to assert the opposite: that the same configuration is valid.

---

7. Metrics (delta from v0.4.0)

7.1 Unchanged

· HHI
· Impact(f)
· Exposure, ImplImpact
· Impact_B+
· Impact_min(d), Impact_max(d)
· Impact_corr(g), Impact_corr_max, Impact_corr(G)

7.2 No new metrics

v0.5.0 adds no new metrics. The same metric surface is used, on a larger
input space.

---

8. Semantics of Capable under overlap

Capable(c, g) and Capable(c, G) do not change. The set of dependencies
considered failed is what changes: for Capable(c, g), the members of g;
for Capable(c, G), the union of members across groups in G.

No transitive closure is applied. Capable(c, g) for g = runtime-stack
evaluates only against runtime-A and runtime-B. provider-C is not
considered failed because of g.

---

9. V5-01 experiment

9.1 Design

Two configurations, A and B, identical in every field except for
the composition of provider-stack.

A — disjoint:

```json
{
  "correlation_groups": {
    "runtime-stack": ["runtime-A", "runtime-B"],
    "provider-stack": ["provider-C"]
  }
}
```

B — overlapping:

```json
{
  "correlation_groups": {
    "runtime-stack": ["runtime-A", "runtime-B"],
    "provider-stack": ["runtime-B", "provider-C"]
  }
}
```

9.2 Expected results

Measurement A (disjoint) B (overlapping)
Impact_corr(runtime-stack) (impact of A, B) (impact of A, B)
Impact_corr(provider-stack) (impact of C) (impact of B, C)
Impact_corr_max max of the above max of the above
Impact_corr(G) (both groups) A, B, C A, B, C

9.3 What the experiment demonstrates

In A, provider-stack can only disable provider-C. In B,
provider-stack can disable both runtime-B and provider-C because
runtime-B is a member.

The impact of provider-stack alone is strictly greater in B than in A.
The union of both groups is the same (A, B, C) in both configurations,
because the union absorbs the extra membership.

Key property demonstrated: overlap adds representational power at the
per-group level, not at the union level. A reader using only the
Impact_corr(G) (all-groups) value would not notice the difference. A
reader using Impact_corr(g) for provider-stack alone would notice it.

9.4 Required negative test

The experiment must include a test that explicitly asserts:

Impact_corr(runtime-stack) in B does not disable provider-C.

This verifies that transitive closure is not applied. The failure of
runtime-stack disables runtime-A and runtime-B only; provider-C
remains capable.

---

10. Non-claims

v0.5.0 does not claim:

1. No statistical correlation. No coefficient is encoded, estimated, or
   asserted.
2. No co-failure probability. The model remains deterministic.
3. No transitive failure propagation. Sharing a dependency does not
   propagate failure between groups. This is stated positively: it is a
   design decision, not an oversight.
4. No identical-implementation claim.
5. No independence claim outside groups.
6. No dependency discovery.
7. No causal analysis.

---

11. Relationship to prior versions

v0.5.0 is additive over v0.4.0 in the following precise sense:

· Every v0.4.0 configuration is a valid v0.5.0 configuration.
· Every v0.4.0 metric value is reproduced identically in v0.5.0, because
  the failure sets are identical for disjoint configurations.
· Every v0.4.0 test passes unchanged, except tests that asserted E42
  must now assert the opposite.

The change is a relaxation of a scope constraint. It removes a
restriction, not adds one.

---

12. Deliverables map

Phase Deliverable
V5-01 This specification
V5-02 Remove E42 from validate.py; update v0.4.0 tests
V5-03 Verify compute_impact_corr_all handles overlap correctly
V5-04 V5-01 experiment (disjoint vs overlapping)
V5-05 Paper, tag v0.5.0, GitHub release, Zenodo, PyPI

---

13. Summary

v0.5.0 asks: does allowing overlap add representation?

It answers: yes, at the per-group level, not at the union level.

The construct is the same correlation groups, with the E42 restriction
removed. The semantics are unchanged: failure of a group disables its
members only, with no transitive closure. The experiment is V5-01:
disjoint vs overlapping, where the per-group impact of the overlapping
group is strictly greater.

The addition is small. The representational gain is real. It is computed,
not asserted.
