# B1-R2 — an independent implementation reproduces the powered second-order null

**Verdict: `INFORMATIVE_NULL`.** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · independent implementation, **same team** · external review
**NOT OBTAINED** · model calls **0**.

## Question

B1-R replicated RSI-B1's informative null with the **same engine**. This study re-implements the
same four-arm design from scratch with a different RNG (NumPy PCG64) and a different code path,
on fresh salts frozen before the run.

## Result

| quantity | RSI-B1 | B1-R | B1-R2 (independent) |
|---|---|---|---|
| effect (P1−P0) | +0.006645 | +0.001555 | **+0.005028** |
| MDE (80%) | 0.017159 | 0.016734 | **0.014380** |
| class | INFORMATIVE_NULL | INFORMATIVE_NULL | **INFORMATIVE_NULL** |

- **P1 − R = +0.383867**: adaptive selection beats random.
- **P1 − X2 = -0.007904**: **not** better than simply doubling the budget.
- Three implementations/seeds now land inside SESOI: the second-order meta-policy has no
  demonstrated advantage at this budget.

## Limits

Same team, different implementation — not an external review. Simulated candidates (K=12,
noise sd 0.15, SESOI 0.05); one host; no independent reviewer. Not RSI, not AGI.
