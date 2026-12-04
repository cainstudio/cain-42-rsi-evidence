# E333 — Final report: the audit budget

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: NOT_SUPPORTED.** Auditing a certificate costs the verifier its
number of rows. E324's minimax schedule ignored that cost. E333 adds the expected-cost
constraint and prices the frontier.

## Equal expected cost (12 primary captured families)

| arm | worst one-lie denial | expected rows audited |
|---|---|---|
| UNIFORM (1/k) | **58.33%** | 17.56 |
| MATCH (constrained optimum at the uniform cost) | **51.25%** | ≤ 17.56 |
| FREE (unconstrained E324 optimum) | 49.44% | 17.38 |
| CHEAPEST (always the smallest certificate) | 100.00% | — |

At the **same expected cost**, the exact re-solve cuts the worst denial by
**7.08%** (strict in
41.7% of families). The
unconstrained optimum costs about the same as uniform (17.38 vs
17.56 rows) and is within 0.01 of the equal-cost optimum in
75.0% of families.

## Hypotheses

| Hypothesis | Verdict |
|---|---|
| H1_cost_is_a_real_constraint | **NOT_SUPPORTED** |
| H2_equal_cost_gain | **SUPPORTED** |
| H3_budget_monotone | **SUPPORTED** |
| H4_cheapest_concentration_fails | **SUPPORTED** |
| H5_affordable_optimum | **SUPPORTED** |
| H6_replication | **SUPPORTED** |
| H7_external_review | **BLOCKED** |

## What the run shows

1. **The cost constraint is not what binds (H1 fails).** The unconstrained optimum's
   expected cost differs from uniform's by at least 5% in only
   16.7% of
   families (threshold 25%). In this certificate geometry the free schedule is already
   affordable; the interesting problem is not a budget squeeze.
2. **At equal cost the exact re-solve is a free improvement.** Worst denial
   58.33% → **51.25%** on the primary salt and
   56.25% → **51.67%** on replication; strict in
   41.7% / 33.3%
   of families; the rest tie because uniform is already minimax (E324).
3. **The frontier is monotone and steep.** Denial is non-increasing over every budget grid
   in every family, and strictly improves from the cheapest to the most expensive budget in
   91.7% of families.
4. **Concentration is a trap.** Always auditing the cheapest certificate gives
   100.00% denial — worse than the equal-cost optimum by
   48.75%. Cheapness does
   not equal safety; the lie row can be covered by the one certificate you chose.
5. **Replication.** The replication salt repeats the gain
   (4.58%), the monotone
   frontier, the concentration trap and the affordability result (100%).

The preregistered verdict is **NOT_SUPPORTED** because H1 (the premise that cost is a
binding constraint) failed. The constructive result — the exact audit is essentially free
at the uniform schedule's cost — holds on both salts.

## The practical rule

Re-solve the cost-constrained minimax LP per certificate set. It costs about what uniform
costs, and at that cost it is strictly better in a large minority of families and never
worse. Do not audit only the cheapest certificate.

## Evidence

Signed bundle `e333-audit-budget-2026-11-25` · standalone verifier `verify_e333_offline.py`
· SHA-256 claim chain over all 48 rows · OMEGA seal.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
