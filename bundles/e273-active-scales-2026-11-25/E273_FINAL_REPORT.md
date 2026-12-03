# E273 — Final report: active identification at larger structure

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: ACTIVE_IDENTIFICATION_SCALES_SUPPORTED.** The E272 disagreement policy scales to a larger rule
class: **9 features, 4 terms of 3 literals, one negation**.

- Primary: active **24/24** exact in **40.83** labels;
  random **17/24** in **79.04**.
- Replication: active **23/24** in **45.25**;
  random **20/24** in **76.58**.
- Budget 48: **21/24** vs **0/24**
  (McNemar p = 4.77e-07).
- Budget 64: **23/24** vs **9/24**.

The label reduction is **48.3%** primary and
**40.9%** replication. All seven run hypotheses passed.

## Hypotheses
| Hypothesis | Verdict |
|---|---|
| H1_active_identifies | **SUPPORTED** |
| H2_fewer_labels | **SUPPORTED** |
| H3_replication | **SUPPORTED** |
| H4_exactness | **SUPPORTED** |
| H5_budget_64 | **SUPPORTED** |
| H6_budget_48 | **SUPPORTED** |
| H7_checkpoint_resume | **SUPPORTED** |
| H8_external_review | **BLOCKED** |

## What this shows
The advantage is not tied to the 8-feature, 3-term world class used in E272. With four terms and
nine features, active disambiguation still identifies nearly every rule and uses about half the
labels of random sampling. Exactness is judged at the identification step; intermediate cover-cap
steps (907) are reported separately and do not invalidate
an exact identification.

## Limits
- constructed noise-free DNF; 9 features, 4 terms of 3 literals, one negation
- the active policy is a disagreement heuristic over enumerated covers, not a learned policy
- 24 sealed worlds per salt; 48 sealed worlds total; 20 seed labels and a 100-label budget
- external reviewer NOT OBTAINED; same team wrote worlds, policy and verifier
- no third-party audit; no model call; no API spend; not general intelligence
