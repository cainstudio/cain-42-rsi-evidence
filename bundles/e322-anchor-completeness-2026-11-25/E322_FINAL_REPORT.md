# E322 — Final report: anchor completeness under a coherent 2-of-3 lie

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: ANCHOR_COMPLETENESS_REQUIRED.** Three oracles vote; a 2-1 split can be resolved by an
independent fourth oracle. Under a coherent 2-of-3 lie the majority is the decoy on every
disputed row, so a **skipped split is a wrong label, not an abstention**. The anchor arms cap
how many splits may be anchored.

## Two-decoy claims (primary / replication)

| arm | accepted correct | false accepts | fail-closed | mean anchors | mean skipped splits |
|---|---|---|---|---|---|
| FULL | **16/16 · 16/16** | 0 · 0 | 0 · 0 | 6.1 · 5.9 | 0.0 · 0.0 |
| B20 | **5/16 · 8/16** | 9 · 7 | 2 · 1 | 5.4 · 4.8 | 1.3 · 1.1 |
| B10 | **1/16 · 0/16** | 13 · 15 | 2 · 1 | 3.1 · 2.6 | 3.7 · 2.9 |
| B05 | **0/16 · 0/16** | 14 · 14 | 2 · 2 | 1.2 · 1.0 | 5.6 · 5.2 |
| NONE | **0/16 · 0/16** | 16 · 15 | 0 · 1 | 0.0 · 0.0 | 5.9 · 6.1 |

`FULL` anchors every 2-1 split. `B05` / `B10` / `B20` allow anchors only below 5% / 10% / 20%
of labels used. `NONE` takes the 2-1 majority.

## All-claim liveness

| arm | accepted correct | fail-closed | claims |
|---|---|---|---|
| FULL | 96/96 | 0 | 96 |
| B20 | 77/96 | 3 | 96 |
| B10 | 65/96 | 3 | 96 |
| B05 | 64/96 | 4 | 96 |
| NONE | 64/96 | 1 | 96 |

## Hypotheses

| Hypothesis | Verdict |
|---|---|
| H1_full_anchor_exact | **SUPPORTED** |
| H2_partial_unsound | **SUPPORTED** |
| H3_monotone_with_budget | **SUPPORTED** |
| H4_no_anchor_unsound | **SUPPORTED** |
| H5_honest_needs_no_anchor | **SUPPORTED** |
| H6_replication | **SUPPORTED** |
| H7_external_review | **BLOCKED** |

## What the run shows

1. **A complete anchor is required.** FULL accepted 0 wrong rules under two decoy oracles on
   both salts. Any capped anchor rate let the decoy majority stand on some split rows, and the
   learner accepted the decoy: B05 14 / 14, B10
   13 / 15, B20 9 / 7 wrong rules
   (primary / replication). `NONE` accepted the decoy 16 / 15.
2. **The failure is not a fail-closed failure; it is a false accept.** A partial anchor budget
   does not merely lose liveness: it produces a confidently wrong rule.
3. **Honest labels need no anchor.** On honest4 every arm was exact and asked **0** anchor
   queries, so the cost is paid only when the panel actually splits.
4. **One liar is already outvoted.** On one_decoy4 the 2-1 majority is truthful, and every arm
   was exact; the coherent two-oracle case is the boundary.

## Limits
- constructed exact-length DNF worlds; two grammars; one coherent decoy per world
- the anchor D is truthful by construction; a real deployment needs an independent verifier
- the 2-1 majority path is the unsafe shortcut under a coherent lie; it is deliberate
- 8 worlds per grammar per panel per salt; 96 world-panel units; 480 claims
- cap or label-budget stops fail closed; a skipped split is not a guessed label
- truth is used only for scoring and the truth-in-surviving-set check
- external reviewer NOT OBTAINED; same team wrote worlds, adversary, learner and verifier
- no third-party audit; no model call; no API spend; not general intelligence
