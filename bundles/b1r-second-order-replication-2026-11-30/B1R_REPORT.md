# B1-R — preregistered fresh-seed replication of the powered second-order null

**Verdict: `INFORMATIVE_NULL`.** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · seed replication, **not an independent implementation** ·
external review **NOT OBTAINED** · model calls **0**.

## Question

RSI-B1 (OMEGA-000001008) tested whether a meta-improved process (P1) beats the base process (P0)
at an equal total evaluation budget. It returned an **informative null**: +0.0066 at MDE 0.0172.
B1-R repeats the same engine and endpoint on **fresh salts frozen before the run**, at the same
planned n (8 campaigns per salt), to see whether that class replicates.

## Result

| quantity | RSI-B1 | B1-R |
|---|---|---|
| effect (P1 − P0) | +0.006645 | **+0.001555** |
| MDE (80%) | 0.017159 | **0.016734** |
| class | INFORMATIVE_NULL | **INFORMATIVE_NULL** |

- **n = 16** paired campaigns; sd 0.023889; MDE 0.016734 < SESOI 0.05.
- **P1 − R = +0.320927**: the adaptive process beats uniform random selection.
- **P1 − X2 = +0.005084**: it is **not** meaningfully better than simply
  doubling the budget (X2), and the point estimate is positive by well under SESOI.
- The sign of the small P1−P0 difference is not stable across seeds (B1 +0.0066, the earlier
  exploratory seed set −0.0069, this preregistered set +0.001555); all are inside their MDEs.
  **No second-order improvement is established.**

## What this establishes

The powered second-order null is **reproducible on fresh salts**: the meta-policy is far better than
random, indistinguishable from own-score at this budget, and not better than a compute-matched 2×
control. This is the decisive negative Track B asked for, now replicated once.

## Limits

Same engine as B1 (a seed replication, not a clean-room reimplementation); simulated candidate
scores (K=12, noise sd 0.15, SESOI 0.05); one host; same team; no external reviewer. Not AGI, not RSI.
