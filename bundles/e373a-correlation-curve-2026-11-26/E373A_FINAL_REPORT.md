# E373-A — Final report: The Source-Correlation Tolerance Curve (negative result)

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: NOT_SUPPORTED.** 240 episodes (2 panels × 5 correlation levels × 24 worlds),
0 model calls. The data source has a 5% fault; the failover anchor shares 0/25/50/75/100% of those
fault rows.

| data panel | 0% | 25% | 50% | 75% | 100% |
|---|---|---|---|---|---|
| p3_m2_ad | **21/24** | **2/24** | **3/24** | **0/24** | **0/24** |
| p5_m3_ad | **20/24** | **5/24** | **2/24** | **0/24** | **0/24** |

## Hypotheses

| Hypothesis | Verdict | Detail |
|---|---|---|
| H1_independent_endpoint_repairs | **SUPPORTED** | share=0 repairs >=18/24 with 0 false accepts in both panels |
| H2_fully_correlated_endpoint_fails | **SUPPORTED** | share=100 verifies <=2/24 in both panels |
| H3_curve_is_monotone | **NOT_SUPPORTED** | verified is non-increasing as the anchor shares more of the data fault, in both panels |
| H4_half_correlation_is_degraded | **SUPPORTED** | share=50 verifies <=12/24 in both panels |
| H5_three_quarters_is_near_fatal | **SUPPORTED** | share=75 verifies <=4/24 in both panels |
| H6_replication_endpoints | **NOT_SUPPORTED** | the replication salt repeats the endpoints at >=9/12 (share=0) and <=2/12 (share=100) |
| H7_external_review | **BLOCKED** | external review NOT OBTAINED |

## The finding: a cliff, not a dial

**A 25% shared fault is already fatal.** The failover repairs **21/24**
and **20/24** when the anchor is independent, but falls to
**2/24** and **5/24**
when the anchor repeats only a quarter of the data fault — **1.25% of all rows**. At 50% it is
**3/24** and **2/24**;
at 75% and 100% it is **0/24** in both panels. **0 false accepts** at every level.

This is the unidentifiability result in practice (E372-U): a coherent corrupted world is indistinguishable
from the truth, so even a small shared channel is enough to make the failover claim fail closed. Independence
is not a dial; the tolerance is near zero.

## Why the verdict is NOT_SUPPORTED

H1, H2, H4 and H5 are supported: the endpoints, the half-way degradation and the near-fatal 75% point
behave as predicted. The verdict is negative because:

- **H3 (monotone):** the primary p3 curve goes 21 → 2 → **3** → 0 → 0; the 2 → 3 step is a one-episode
  reversal. The overall shape is a cliff, but it is not strictly monotone in the preregistered sense.
- **H6 (replication endpoints):** the replication salt repaired **8/12**
  on the p5 panel at share=0, one short of the 9/12 gate (the p3 panel reached
  **11/12**).

The negative is published unchanged. The next experiment is a powered replication of the curve with
more worlds, not a relabelled verdict.

## What this does not show

Constructed exact-DNF worlds; the data coalition is a deterministic designed policy, not a model; one
hash-selected 5% data fault; the anchor shares a hash-selected k% subset; the failover anchor is a
3-oracle source whose residual independence is assumed, not proven; the 80-row audit is uniform; no
optimal adversary is claimed. Rows are a design cost, not money or latency. One host, 0 model calls,
engine source withheld, external reviewer **NOT OBTAINED**.
