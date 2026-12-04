# E331 — Final report: does the audit schedule transfer?

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: NOT_SUPPORTED.** E324 showed that a per-world minimax audit
distribution cuts the worst one-lie denial. E331 asks the deployment question: if the
verifier reuses a schedule learned on other worlds, does it still hold?

## The primary result (fresh salt, 12 captured targets, 60 source-target pairs)

| arm | one-lie denial |
|---|---|
| ORACLE (target's own minimax; not deployable) | **52.22%** |
| UNIFORM (1/k) | 62.50% |
| MEAN transferred source schedule | **78.61%** |
| POOL_ROBUST (minimax over the source union) | 81.25% |
| POOL_AVG (mean source schedule) | 70.44% |
| NEAREST (closest coverage signature) | 75.69% |
| SHRINK50 (halfway to uniform) | 69.72% |

A schedule fitted to one world is **not** a schedule for the next. It more than doubles
the oracle denial (52.22% → **78.61%**), and it is worse than
naive uniform (62.50%) on **91.7%** of
targets. The replication salt repeats it: 46.94% → 74.31% against
uniform 52.08%.

## Hypotheses

| Hypothesis | Verdict |
|---|---|
| H1_transfer_loses_to_oracle | **SUPPORTED** |
| H2_transfer_loses_to_uniform | **SUPPORTED** |
| H3_robust_pooling_helps | **NOT_SUPPORTED** |
| H4_robust_still_loses_to_uniform | **SUPPORTED** |
| H5_concentration_predicts_fragility | **NOT_SUPPORTED** |
| H6_shrinkage_insufficient | **SUPPORTED** |
| H7_replication | **SUPPORTED** |
| H8_external_review | **BLOCKED** |

## What the run shows

1. **Transfer fragility is real and large.** Mean gap to the target oracle is
   **26.39%** on the primary salt and
   **27.36%** on replication; the transferred
   schedule is worse than uniform by **16.11%**
   and **22.22%**.
2. **Pooling is not a reliable fix.** On the primary salt the robust pooled schedule was
   *worse* than the mean transfer (+2.64%),
   better on only 25.0% of targets; on
   the replication salt it helped (4.17%
   above uniform instead of +16.11%).
   The sign is salt-dependent, so H3 fails as preregistered.
3. **Pooling still loses to uniform on both salts**
   (+18.75% primary;
   +4.17% replication above uniform).
   A conservative hedge is not a substitute for re-solving on the world in front of you.
4. **Concentration predicts the gap** (Spearman
   0.466 primary,
   0.488 replication), but
   nearest-source matching is not neutral: it improved the mean by
   -2.92%, outside
   the preregistered 2-point "does not help" band. H5 therefore fails on its second clause.
5. **Half-shrinkage is insufficient** (+7.22%
   above uniform; +11.11% on replication).
   The fragility is not a small calibration error that a 50/50 prior can absorb.

The preregistered verdict is **NOT_SUPPORTED** because H3 and H5 failed. The core finding
— a transferred point-optimal schedule is worse than uniform — is supported on both salts
with a large effect, and is the result to carry forward.

## The practical rule

Do not transfer a point-optimal audit schedule. Re-solve the minimax LP on the world in
front of you (it is cheap), or fall back to uniform. Pooling and shrinkage reduce the
damage but neither recovers the uniform baseline on both salts.

## Evidence

Signed bundle `e331-schedule-transfer-2026-11-25` · standalone verifier
`verify_e331_offline.py` · SHA-256 claim chain over all 48 rows · OMEGA seal.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
