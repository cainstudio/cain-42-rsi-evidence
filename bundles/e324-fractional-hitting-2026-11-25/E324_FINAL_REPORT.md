# E324 — Final report: the fractional hitting number

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: NOT_SUPPORTED.** E317 priced one-lie denial under a **uniform**
choice of certificate: max_cover/k. The verifier chooses the distribution, so E324 solves the
minimax audit LP. By strong duality its value is **1/τ***, the family's fractional hitting
number.

| quantity | value |
|---|---|
| captured families (k=2 / k=4) | 24 / 23 |
| overlapping family cells (k=2 and 4) | 38 |
| overlapping cells where the optimal policy **strictly** beats uniform | **7** |
| overlapping cells where **uniform is already optimal** | **31** |
| mean one-lie denial, uniform, k=4 | 55.43% |
| mean one-lie denial, optimal, k=4 | **48.55%** |
| mean improvement, k=4 | **6.88%** (max 25.0 points) |
| mean fractional hitting number τ*, k=4 | **2.087** |
| non-uniform optimal distribution, k=4 | 78.3% |
| primal-dual equality | holds (max gap 0.00e+00) |

## Hypotheses

| Hypothesis | Verdict |
|---|---|
| H1_optimal_audit_beats_uniform | **NOT_SUPPORTED** |
| H2_primal_dual_equal | **SUPPORTED** |
| H3_cannot_beat_disjoint | **SUPPORTED** |
| H4_improvement_k4 | **SUPPORTED** |
| H5_nonuniform_policy | **SUPPORTED** |
| H6_replication | **SUPPORTED** |
| H7_external_review | **BLOCKED** |

## What the run shows

1. **The optimal audit is real but not universal.** On average it cuts the worst one-lie
   denial from **55.43%** to **48.55%** at k=4 — **6.88%**
   points, up to 25. But it strictly beats uniform in only **7 of 38**
   overlapping cells. In **31** the uniform policy is already minimax.
2. **Why uniform can be optimal despite overlap.** When every row lies in exactly the same
   number of certificates (a symmetric 2-cover), every distribution has a row with the same
   total weight; the fractional hitting number equals the max cover. Re-weighting cannot help.
3. **The fractional hitting number is the right quantity.** The primal value t* equals the
   dual value λ* to machine precision (H2), and t* ≥ 1/k always (H3): an optimal policy can
   narrow the gap to disjointness but never beat it.
4. **The policy is often non-uniform.** 78.3%
   of k=4 families have a non-uniform optimal p. A non-uniform p can still achieve the same t,
   so non-uniformity is necessary for improvement in the asymmetric cases but not sufficient.
5. **Replication.** The replication salt repeats primal-dual equality and a mean improvement
   above the 0.02 gate.

The preregistered H1 required strict improvement in **every** overlapping family. That failed,
so the verdict is **NOT_SUPPORTED** despite H2-H6. The result is a partial: an optimal audit
distribution is a real lever on average, not a universal one.

## Evidence

Signed bundle `e324-fractional-hitting-2026-11-25` · standalone verifier `verify_e324_offline.py` ·
tamper suite · SHA-256 claim chain over all 48 rows · OMEGA seal.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
