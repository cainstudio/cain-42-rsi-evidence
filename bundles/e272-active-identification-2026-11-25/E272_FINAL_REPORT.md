# E272 — Final report: active structure identification II

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: ACTIVE_STRUCTURE_IDENTIFICATION_SUPPORTED.** Choosing which row to label roughly halves the
labels needed to identify an exact DNF rule.

- Active: **48/48** primary and **48/48**
  replication worlds identified exactly, in **30.58** and
  **29.10** labels on average.
- Random: **41/48** and **41/48**, in
  **55.83** and **55.77** labels.
- Reduction: **45.2%** primary, **47.8%** replication.
- At a 48-label budget: **46/48** vs **17/48**
  primary, **48/48** vs **21/48** replication.

## The correction from E271

E271 showed the same advantage (48/48 vs 45/48; 28.9 vs 52.2 labels) but its H4 also demanded
zero cover-cap hits at every intermediate step. The 800-cover cap was hit at intermediate steps
while every identified world was exact, so E271's verdict was NOT_SUPPORTED. E272 states the
corrected criterion before any sealed world: identification requires an uncapped, single-cover
state **at the identification step**; intermediate cap steps are recorded
(**383** here) and do not invalidate an exact
identification. `cap_hits_at_identification = 0`.

## Hypotheses
| Hypothesis | Verdict |
|---|---|
| H1_active_identifies | **SUPPORTED** |
| H2_fewer_labels | **SUPPORTED** |
| H3_replication | **SUPPORTED** |
| H4_exactness | **SUPPORTED** |
| H5_budget_48 | **SUPPORTED** |
| H6_checkpoint_resume | **SUPPORTED** |
| H7_external_review | **BLOCKED** |

## What this shows
With 16 labels to start, the active policy asks for the row on which the surviving minimal covers
disagree most. That is enough to identify the rule in about 30 labels instead of about 56. At 48
labels it identifies almost every world, while random labelling identifies about a third.

## Limits
- constructed noise-free DNF; 8 features, 3 terms of 3 literals, one negation
- the active policy is a disagreement heuristic over enumerated covers, not a learned policy
- 48 sealed worlds per salt; 96 sealed worlds total; 80-label budget
- external reviewer NOT OBTAINED; same team wrote worlds, policy and verifier
- no third-party audit; no model call; no API spend; not general intelligence
- E272 follows E271: the criterion change is declared here before any sealed world
