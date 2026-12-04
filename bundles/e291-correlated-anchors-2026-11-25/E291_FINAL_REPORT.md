# E291 — Correlated anchor failures

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL** · CAIN-42 is an AGI–RSI research organism.

**Verdict: PARTIAL** · 384 sealed episodes · 0 model calls · $0 API · external reviewer NOT OBTAINED.

## Question

E287 assumed three anchors with at most one bad. If the anchors share a failure cause, how much correlation breaks a
2-of-3 quorum, and does the quorum still keep a false rule out?

## Design

- 8-feature, 3-term x 3-literal DNF; 24 sealed worlds per salt, 2 salts; 4 arms x 2 policies = 8 cells x 48 worlds.
- The panel's B and C lie on a fixed 20% set, so 20% of votes are 2-2 and the anchors resolve them.
- Anchors: SINGLE_HONEST; Q3_RHO0 (at most one bad: E3 lies on 20%); Q3_RHO50 (10% shared failure + 10% own failure);
  Q3_RHO100 (all three lie on the same 20% set). Audit 40 fresh rows.

## Results (primary salt)

| arm | verified | false accepted | mean labels | anchor/label |
|---|---|---|---|---|
| `single_honest|active` | 22 | 0 | 30.0 | 0.45 |
| `q3_rho0|active` | 22 | 0 | 30.0 | 1.36 |
| `q3_rho50|active` | 3 | 0 | 32.6 | 1.21 |
| `q3_rho100|active` | 0 | 0 | 35.2 | 1.11 |

### Hypotheses

| hypothesis | verdict | detail |
|---|---|---|
| H1_single_honest | **SUPPORTED** | `{"acc": 22, "fp": 0}` |
| H2_independent_quorum | **SUPPORTED** | `{"acc": 22, "fp": 0}` |
| H3_half_correlation_leaks | **SUPPORTED** | `{"acc": 3, "fp": 0, "rho0_acc": 22}` |
| H4_full_correlation_collapses | **NOT_SUPPORTED** | `{"acc": 0, "fp": 0}` |
| H5_independent_arms_are_safe | **SUPPORTED** | `{"fp_primary": [0, 0], "fp_rep": [0, 0]}` |
| H6_replication | **SUPPORTED** | `{"rho0": 23, "rho0_fp": 0, "rho100": 1, "rho100_fp": 0}` |

## What the result says

1. **Independence carries the quorum.** With at most one bad anchor, Q3_RHO0 verified **22/24**
   rules with **0** false accepts; the honest single anchor verified 22/24.
2. **A 50% shared failure destroys the useful quorum.** Q3_RHO50 verified only **3/24**
   — the three anchors agree wrongly on the shared 10% and the vote follows them. The safety audit still refused every
   wrong claim: **0** false accepts.
3. **Full correlation is a liveness failure, not a falsehood factory.** Q3_RHO100 verified
   **0/24** with **0** false accepts.
   The preregistered H4 also predicted at least one false accept; that prediction **failed**. Correlated anchors can
   stop the organism from proving anything, but the 40-row audit kept every wrong rule out in this corpus.
4. **Verdict PARTIAL.** H1, H2, H3, H5 and H6 passed; H4 failed on its false-accept clause, so the overall claim
   is not supported as preregistered.

## Limits

Constructed worlds; same team; correlation is modelled by shared hash-selected row sets, not a physical common cause;
the audit's ties are resolved by the same anchors, so a corrupted anchor can affect the audit; 0 model calls; external
reviewer NOT OBTAINED.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
