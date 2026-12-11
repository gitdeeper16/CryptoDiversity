# CryptoDiversity v0.4.0 — Dependency Correlation

**Samir Baladi**
Ronin Institute for Independent Scholarship / Rite of Renaissance

**Version:** 0.4.0
**Date:** 2026-12-11
**DOI:** 10.5281/zenodo.25082790
**Builds on:** v0.3.0 (10.5281/zenodo.25081572)

---

## Abstract

CryptoDiversity v0.1.0–v0.3.0 measured cryptographic diversity along two
axes (mathematical family and implementation) and bounded the impact of
uncertain dependencies. Across all these versions, one modeling assumption
remained fixed: dependencies fail independently. This assumption is
convenient but frequently false. Two dependencies can fail together because
they share a runtime, a registry, a kernel, a maintainer, or a cloud region.

v0.4.0 introduces **dependency correlation**: a declared shared failure unit.
The analyst names a set of dependencies that fail together. The model
computes three quantities — per-group impact, maximum individual impact, and
combined impact — and makes the gap between independent and correlated
modeling **computable**.

The key result (V4-01) is a simple gap: in a two-component system with two
apparently independent runtimes, the independent model bounds single-failure
impact at 0.5; the correlated model shows the true bound is 1.0. The hidden
loss is 0.5. It is not asserted; it is computed.

The release is additive. It adds one schema field, three validation codes,
three metric values, and one experiment. Every prior metric and every prior
test is preserved.

---

## 1. Motivation

v0.3.0 made a precise move: it replaced "a possible dependency might exist"
with a deterministic pair of bounds, `Impact_min` and `Impact_max`. The move
was deliberate. It avoided probabilities and kept the model verifiable.

v0.4.0 makes a parallel move on a different axis. It replaces "dependencies
fail independently" with a deterministic set of declared shared failure
units. Again no probability, no coefficient, no inference — only a declared
fact and its computed consequence.

The research question is:

> **Can dependency correlation reveal resilience losses that remain hidden
> when dependencies are modeled as independent failure units?**

The answer, in v0.4.0, is: yes, and the gap is computable.

---

## 2. What is added

v0.4.0 adds:

1. A new field in `Configuration`: `correlation_groups`.
2. Three validation error codes: E40, E41, E42.
3. Three new metric quantities:
   - `Impact_corr(g)` — per-group impact.
   - `Impact_corr_max` — maximum individual impact.
   - `Impact_corr(G)` — combined impact of all groups failing simultaneously.
4. A new CLI flag: `--with-correlation`.
5. A new experiment: V4-01.

The release does not modify or replace any v0.3.0 behavior.

---

## 3. Definitions

### 3.1 Correlation group

A **correlation group** is a named set of dependencies declared to share a
single modeled failure event.

Membership does **not** assert:

- statistical correlation,
- identical implementation,
- co-occurrence probability,
- causal relationship.

Membership **does** assert: if the group fails, all its member dependencies
are modeled as failing simultaneously.

### 3.2 Scope

- Each dependency belongs to at most one group.
- Groups may not reference other groups.
- Dependencies outside any group are modeled as failing independently.

### 3.3 Impact under a failure set

For a group `g`:

```

Impact_corr(g) = |{ c : not Capable(c, g) }| / N

```

For a set of groups `G`:

```

Impact_corr(G) = |{ c : not Capable(c, G) }| / N

```

Where `Capable` retains its v0.2.0–v0.3.0 definition. Only the failure set
changes; the capability predicate does not.

### 3.4 Maximum individual impact

```

Impact_corr_max = max_{g in Groups} Impact_corr(g)

```

---

## 4. Three distinct report quantities

v0.4.0 reports three quantities. They are not interchangeable.

| Quantity | Symbol | Meaning |
|---|---|---|
| Per-group impact | `Impact_corr(g)` | Each group alone |
| Maximum individual impact | `Impact_corr_max` | Worst single-group |
| Combined impact | `Impact_corr(G)` | All groups simultaneous |

**Rules:**

1. `Impact_corr_max` does not replace the per-group values.
2. `Impact_corr(G)` is not assumed to be a sum or average. It is computed
   directly from `Capable(c, G)`.

---

## 5. Schema and validation

### 5.1 Schema addition

```json
"correlation_groups": {
  "<group_name>": ["<dep_1>", "<dep_2>", "..."]
}
```

The field is optional. Absence or {} yields v0.3.0 behavior.

5.2 Validation codes

Code Trigger
E40_CORRELATION_GROUP_EMPTY Group with no members
E41_CORRELATION_GROUP_UNKNOWN_DEP Member not declared in any implementation
E42_CORRELATION_GROUP_OVERLAP Same dependency in two groups

No E43 is added: the schema cannot produce self-reference.

---

6. V4-01 experiment

6.1 Design

Two configurations, identical except for correlation_groups.

A — independent:

```json
{
  "implementations": {
    "Lib-A": {"dependencies": ["runtime-A"]},
    "Lib-B": {"dependencies": ["runtime-B"]}
  }
}
```

B — correlated:

```json
{
  "implementations": {
    "Lib-A": {"dependencies": ["runtime-A"]},
    "Lib-B": {"dependencies": ["runtime-B"]}
  },
  "correlation_groups": {
    "shared-runtime": ["runtime-A", "runtime-B"]
  }
}
```

6.2 Expected results

Measurement A B
Failure of runtime-A alone 0.5 —
Failure of runtime-B alone 0.5 —
Failure of shared-runtime — 1.0

6.3 Observed results

Quantity Value
A correlation None
B correlation.num_groups 1
B correlation.max_impact 1.0
B correlation.max_group shared-runtime
B correlation.combined_impact 1.0
B correlation.combined_incapable ["Lib-A", "Lib-B"]

6.4 Interpretation

In A, the independent model bounds single-failure impact at 0.5. A reader
using only A would conclude: no single failure event can disable more than
half the system.

In B, the same two dependencies form a declared shared failure unit. The
unit, failing, disables 1.0 of the system. The independent bound of 0.5 is
not the true upper bound; the correlated bound of 1.0 is.

The gap, 0.5, is the resilience loss hidden by independent modeling.

---

7. Non-claims

v0.4.0 explicitly does not claim:

1. No statistical correlation. No coefficient is encoded, estimated, or
   asserted.
2. No co-failure probability. The model is deterministic.
3. No identical-implementation claim. Members of a group are not
   asserted to be the same library, version, or artifact.
4. No independence claim outside groups. Dependencies outside any group
   are not asserted to be statistically independent; they are simply
   modeled as failing independently, as in v0.1.0–v0.3.0.
5. No dependency discovery. Correlation groups are declared by the
   analyst.
6. No causal analysis. The model does not identify causes.

---

8. Relationship to prior versions

v0.4.0 is additive.

· All v0.1.0–v0.3.0 metrics are unchanged.
· All v0.1.0–v0.3.0 tests pass unchanged.
· A v0.3.0 configuration with no correlation_groups is a valid v0.4.0
  configuration and produces identical output.

The regression suite (21 parametrized tests over configs from v0.1.0,
v0.2.0-beta, and v0.3.0) confirms this.

---

9. Implementation

Component Change
config.py Configuration.correlation_groups, loader
validate.py _validate_correlation_groups, E40-E42
metrics.py compute_impact_corr, compute_impact_corr_all
report.py CorrelationGroupImpact, CorrelationBounds, Report.correlation
cli.py --with-correlation flag

Tests: 458 passing (v0.3.0 had 388). Coverage: 91%.

---

10. Open questions

Deferred to later versions:

· Pairwise correlation coefficients.
· Overlapping groups.
· Nested groups.
· Probabilistic shared failure.
· Discovery of groups from data.
· Temporal correlation.

Each would require data or assumptions not available at v0.4.0.

---

11. Summary

v0.4.0 asks: does independent-failure modeling hide resilience loss?

It answers: yes, and the hidden loss is computable.

The construct is declared correlation groups: deterministic,
verifiable, free of probability. The experiment is V4-01: a two-component
system whose independent bound (0.5) is not the true bound (1.0).

The gap is not asserted. It is computed.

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
· Baladi, S. (2026). CryptoDiversity v0.3.0: Dependency Uncertainty. Zenodo.
  https://doi.org/10.5281/zenodo.25081572
