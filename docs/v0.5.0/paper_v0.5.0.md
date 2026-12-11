# CryptoDiversity v0.5.0 — Overlapping Dependency Correlation

**Samir Baladi**
Ronin Institute for Independent Scholarship / Rite of Renaissance

**Version:** 0.5.0
**Date:** 2026-12-11
**DOI:** 10.5281/zenodo.25087474
**Builds on:** v0.4.0 (10.5281/zenodo.25082790)

---

## Abstract

CryptoDiversity v0.4.0 introduced **dependency correlation**: declared shared
failure units that cannot be represented by independent modeling. It
enforced a scope constraint: no dependency could belong to more than one
correlation group. v0.5.0 removes that constraint and asks whether the
resulting overlap adds representational power.

The answer is: yes, at the per-group level, not at the union level. A single
group's impact can increase when it shares a member with another group. The
union of all groups is unchanged, because the union already absorbed the
shared member.

The experiment V5-01 makes the gain explicit: `Impact_corr(provider-stack)`
goes from 1/3 in the disjoint configuration to 2/3 in the overlapping one,
while `Impact_corr(G)` remains 1.0 in both. The gap is 1/3, and it is computed,
not asserted.

The change is a relaxation of a scope constraint. It removes a restriction,
not adds one. The model remains deterministic. There is no transitive closure:
failure of a group affects only its members.

---

## 1. Motivation

v0.4.0 made dependency correlation a first-class modeling construct. The
analyst declares a set of dependencies that fail together; the model computes
per-group, maximum, and combined impact.

The scope constraint was deliberate. It kept the model small and kept E42
(`CORRELATION_GROUP_OVERLAP`) as a clear boundary. But it excluded a common
situation: a runtime may belong to a "runtime-stack" failure unit and to a
"provider-stack" failure unit at the same time. v0.4.0 could not represent
this. v0.5.0 can.

The research question is:

> **Can overlapping shared failure units reveal additional resilience losses
> that cannot be represented by disjoint dependency correlation groups?**

The answer, in v0.5.0, is: yes, and the gap is computable.

---

## 2. What is added

v0.5.0 adds:

1. The **removal** of `E42_CORRELATION_GROUP_OVERLAP`.
2. The ability for a dependency to belong to more than one correlation group.
3. The V5-01 experiment showing the representational gain.
4. A clarified semantics for the union of overlapping groups.

The release adds no new metrics, no new schema fields, and no new validation
codes (it removes one).

---

## 3. Definitions

### 3.1 Correlation group (unchanged)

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
- Groups still may not reference other groups. Members are dependency names
  only.
- Dependencies outside any group are modeled as failing independently.

### 3.3 No transitive failure propagation (critical)

> Failure of a group `g` disables only the dependencies that are members of
> `g`. It does not propagate to dependencies that share membership with `g`
> in other groups. There is no transitive closure.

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

3.4 Impact of a single correlation group (unchanged)

For a correlation group g:

```
Impact_corr(g) = |{ c : not Capable(c, g) }| / N
```

3.5 Maximum individual impact (unchanged)

```
Impact_corr_max = max_{g in Groups} Impact_corr(g)
```

3.6 Impact of simultaneous multi-group failure (clarified)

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

5. Schema and validation

5.1 Schema (unchanged)

No schema change. correlation_groups remains:

```json
"correlation_groups": {
  "<group_name>": ["<dep_1>", "<dep_2>", "..."]
}
```

5.2 Validation (delta from v0.4.0)

Code v0.4.0 v0.5.0
E40_CORRELATION_GROUP_EMPTY Active Active
E41_CORRELATION_GROUP_UNKNOWN_DEP Active Active
E42_CORRELATION_GROUP_OVERLAP Active Removed

No new codes are added.

---

6. V5-01 experiment

6.1 Design

Two configurations, identical except for the membership of
provider-stack.

A — disjoint:

```json
"correlation_groups": {
  "runtime-stack": ["runtime-A", "runtime-B"],
  "provider-stack": ["provider-C"]
}
```

B — overlapping:

```json
"correlation_groups": {
  "runtime-stack": ["runtime-A", "runtime-B"],
  "provider-stack": ["runtime-B", "provider-C"]
}
```

6.2 Observed results

Measurement A (disjoint) B (overlapping)
Impact_corr(runtime-stack) 2/3 (A, B) 2/3 (A, B)
Impact_corr(provider-stack) 1/3 (C) 2/3 (B, C)
Impact_corr_max 2/3 2/3
Impact_corr(G) 1.0 (A, B, C) 1.0 (A, B, C)

6.3 Interpretation

In A, provider-stack can only disable provider-C. Its Impact_corr is
1/3.

In B, provider-stack can disable both runtime-B and provider-C. Its
Impact_corr is 2/3.

The gap is 1/3. It is the representational gain of overlap at the
per-group level.

The union is the same in both (A, B, C), because runtime-B was already
in the union of A via runtime-stack. A reader using only Impact_corr(G)
would not notice the difference. A reader using Impact_corr(provider-stack)
alone would.

6.4 Required negative test

The experiment verifies explicitly that runtime-stack failure does not
disable provider-C. This confirms that no transitive closure is applied.

---

7. Non-claims

v0.5.0 does not claim:

1. No statistical correlation. No coefficient is encoded, estimated, or
   asserted.
2. No co-failure probability. The model remains deterministic.
3. No transitive failure propagation. Sharing a dependency does not
   propagate failure between groups. This is a positive design statement.
4. No identical-implementation claim.
5. No independence claim outside groups.
6. No dependency discovery.
7. No causal analysis.

---

8. Relationship to prior versions

v0.5.0 is additive over v0.4.0 in the following precise sense:

· Every v0.4.0 configuration is a valid v0.5.0 configuration.
· Every v0.4.0 metric value is reproduced identically in v0.5.0, because the
  failure sets are identical for disjoint configurations.
· Every v0.4.0 test passes unchanged, except tests that asserted E42 must
  now assert the opposite.

The change is a relaxation of a scope constraint. It removes a
restriction, not adds one.

---

9. Implementation

Component Change
validate.py E42_CORRELATION_GROUP_OVERLAP removed
validate.py unused seen_deps dict removed
Tests test_overlap_triggers_e42 -> test_overlap_is_valid
Tests test_e42_location removed
Tests 11 new tests in test_v5_overlap.py

Tests: 476 passing (v0.4.0 had 458). Coverage: 91%.

---

10. Open questions

Deferred to later versions:

· Dynamic correlation (v0.6.0) — groups that change over time.
· Probabilistic correlation (v0.7.0) — probabilities and coefficients, if
  data and defensible statistical assumptions are available.
· Correlation discovery (v0.8.0) — inferring groups from evidence.

None of these is required for the v0.5.0 research question.

---

11. Summary

v0.5.0 asks: does allowing overlap add representation?

It answers: yes, at the per-group level, not at the union level.

The construct is the same correlation groups, with the E42 restriction
removed. The semantics are unchanged: failure of a group disables its
members only, with no transitive closure. The experiment is V5-01:
disjoint vs overlapping, where the per-group impact of the overlapping
group is strictly greater.

The addition is small. The representational gain is real. It is computed,
not asserted.

---

References

· Herfindahl, O. C. (1950). Concentration in the steel industry.
· Shor, P. W. (1997). Polynomial-time algorithms for prime factorization
  and discrete logarithms on a quantum computer. SIAM J. Comput., 26(5),
  1484–1509.
· Mosca, M. (2018). Cybersecurity in an era with quantum computers: Will we
  be ready? IEEE Security & Privacy, 16(5), 38–41.
· Bernstein, D. J., & Lange, T. (2017). Post-quantum cryptography. Nature,
  549(7671), 188–194.
· Avizienis, A., & Chen, L. (1977). On the effectiveness of N-version
  programming. FTCS-7, 45–51.
· Knight, J. C., & Leveson, N. G. (1986). An experimental evaluation of the
  assumption of independence in multiversion programming. IEEE TSE,
  SE-12(1), 96–109.
· Littlewood, B., Popov, P., & Strigini, L. (2001). Modeling software design
  diversity: A review. ACM Computing Surveys, 33(2), 177–208.
· Baladi, S. (2026). CryptoDiversity v0.4.0: Dependency Correlation. Zenodo.
  https://doi.org/10.5281/zenodo.25082790
