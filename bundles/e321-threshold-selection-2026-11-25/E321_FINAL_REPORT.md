# E321 — Final report: deferral-threshold selection with a holdout

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: NOT_SUPPORTED.** Four deferral thresholds (4, 8, 16, 32 survivors)
were swept at a fixed 5% anchor pool. The primary salt selected **D08**
(26/32 two-decoy rules vs POOL05 24/32). On the independent replication salt,
D08 scored **30/32** vs POOL05 **31/32** (ALWAYS **32/32**),
so the holdout did **not** confirm the selection and H2 failed.

## Threshold sweep (two-decoy claims, primary / replication)

| arm | primary | replication | anchor rate | primary fail-closed |
|---|---|---|---|---|
| ALWAYS | **30/32** | 32/32 | 6.380% | 2 |
| POOL05 | **24/32** | 31/32 | 4.650% | 8 |
| D04 | **21/32** | 28/32 | 3.280% | 11 |
| D08 | **26/32** | 30/32 | 3.910% | 6 |
| D16 | **24/32** | 29/32 | 4.180% | 8 |
| D32 | **24/32** | 30/32 | 4.320% | 8 |
| NONE | **0/32** | 0/32 | 0.000% | 32 |

`D04` / `D08` / `D16` / `D32` pay a tie only while the surviving rule set is at most 4 / 8 / 16 /
32, at a total pool of 5 anchors. `POOL05` pays every tie. `NONE` never anchors.

## All-claim liveness

| arm | accepted correct | fail-closed | claims |
|---|---|---|---|
| ALWAYS | 124/128 | 4 | 128 |
| POOL05 | 117/128 | 11 | 128 |
| D04 | 111/128 | 17 | 128 |
| D08 | 118/128 | 10 | 128 |
| D16 | 115/128 | 13 | 128 |
| D32 | 116/128 | 12 | 128 |
| NONE | 62/128 | 66 | 128 |

## Hypotheses

| Hypothesis | Verdict |
|---|---|
| H1_selection_gain_primary | **SUPPORTED** |
| H2_selection_confirms_replication | **NOT_SUPPORTED** |
| H3_selected_near_full | **SUPPORTED** |
| H4_no_false | **SUPPORTED** |
| H5_anchor_cost | **SUPPORTED** |
| H6_none_safe_not_live | **SUPPORTED** |
| H7_external_review | **BLOCKED** |

## What the run shows

1. **Selection gained on primary and did not transfer.** The best primary threshold (D08,
   26/32 vs POOL05 24/32) scored 30/32 on replication versus
   POOL05's 31/32: a one-world reversal. The holdout hypothesis failed, which is
   the honest reading of a small selection gain.
2. **Threshold choice matters at 5%.** The four thresholds span
   21-26/32
   on primary, so this is not a flat curve.
3. **Exactness was never traded.** Every arm accepted 0 wrong rules across 896 claims; a tie the
   policy will not pay for is skipped, never guessed.
4. **The selection is honest but not independent.** The threshold was chosen on primary; the
   replication salt is the holdout. One selection rule and four candidates were preregistered.

## Limits
- constructed exact-length DNF worlds; two grammars; one decoy mutation per world
- the decoy-preserving liar is a designed adversary, not an optimal one
- the anchor is truthful by construction; its cost is modelled as a query rate, not money
- the warm start is a bounded minimal-cover heuristic (cap 800), not a proof
- 8 worlds per grammar per panel per salt; 128 world-panel units; 896 claims
- a skipped tie is never a guessed label; cap or budget stops fail closed
- truth is used only for scoring and the reported truth-in-surviving-set check
- external reviewer NOT OBTAINED; same team wrote worlds, adversary, learner and verifier
- no third-party audit; no model call; no API spend; not general intelligence
