# E271 — Final report: active structure identification

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: NOT_SUPPORTED.** The active policy identified the exact rule on
**48/48** primary and **47/48** replication
sealed worlds within 80 labels, using **28.88** and
**29.73** labels on average. Random labelling used
**52.21** and **54.23**.
At a 48-label budget active identified **48/48** vs random
**22/48**.

The verdict is **NOT_SUPPORTED** because the preregistered H4 required **zero cover-enumeration
cap hits at every intermediate step**. The cap (800 covers) was hit at **428**
policy steps across all arms and salts, even though every identified world was exact
(`identified_worlds_exact = True`) and identification
itself required an uncapped, single-cover state. The capability result stands; the H4 wording
conflated policy completeness with identification validity. E272 separates the two on fresh salts.

## Hypotheses
| Hypothesis | Verdict |
|---|---|
| H1_active_identifies | **SUPPORTED** |
| H2_fewer_labels | **SUPPORTED** |
| H3_replication | **SUPPORTED** |
| H4_exactness | **NOT_SUPPORTED** |
| H5_budget_48 | **SUPPORTED** |
| H6_checkpoint_resume | **SUPPORTED** |
| H7_external_review | **BLOCKED** |

## What this shows
Choosing which row to label roughly halves the labels needed to identify the exact DNF rule
(about 29 vs 52), and at a 48-label budget it identifies every primary world vs fewer than half
under random labelling. The policy is a disagreement heuristic over the minimal covers still
consistent with the observed labels.

## Limits
- constructed noise-free DNF; 8 features, 3 terms of 3 literals, one negation
- the active policy is a disagreement heuristic over enumerated covers, not a learned policy
- 48 sealed worlds per salt; 96 sealed worlds total; 80-label budget
- external reviewer NOT OBTAINED; same team wrote worlds, policy and verifier
- no third-party audit; no model call; no API spend; not general intelligence
