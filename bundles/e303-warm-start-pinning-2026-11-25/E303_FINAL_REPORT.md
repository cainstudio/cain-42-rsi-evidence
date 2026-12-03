# E303 — Final report: warm-start exact pinning

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: WARM_START_PINNING_SUPPORTED.** E301's cold-start cap is gone. A bounded
minimal-cover phase before sound enumeration lifted **WARM** to **128/128**
accepted-correct rules with **0** false accepts on the same two grammars, the same four
panels and the same decoy-preserving adversary. **COLD** accepted 72/128 and
failed closed 56 times; WARM failed closed 0. The mechanism control held:
**WARM3** — the same warm start under a three-oracle strict majority — still accepted
**32** wrong rules under two decoy colluders, so the warm start fixed the cap and not the
captured labels. The anchor cost was **6.9%** of labels.

## Key cells (primary salt)

| grammar | panel | arm | accepted correct | false accepts | fail-closed | mean labels | mean warm | mean anchors |
|---|---|---|---|---|---|---|---|---|
| A | honest4 | COLD | **8/8** | 0 | 0 | 29.9 | 0.0 | 0.00 |
| A | honest4 | WARM | **8/8** | 0 | 0 | 30.6 | 10.2 | 0.00 |
| A | two_decoy4 | COLD | **8/8** | 0 | 0 | 29.9 | 0.0 | 6.75 |
| A | two_decoy4 | WARM | **8/8** | 0 | 0 | 30.6 | 10.2 | 6.88 |
| A | two_decoy4 | WARM3 | **0/8** | 8 | 0 | 29.5 | 7.8 | 0.00 |
| B | honest4 | COLD | **2/8** | 0 | 6 | 23.9 | 0.0 | 0.00 |
| B | honest4 | WARM | **8/8** | 0 | 0 | 38.1 | 17.5 | 0.00 |
| B | two_decoy4 | COLD | **2/8** | 0 | 6 | 23.9 | 0.0 | 4.12 |
| B | two_decoy4 | WARM | **8/8** | 0 | 0 | 38.1 | 17.5 | 6.75 |
| B | two_decoy4 | WARM3 | **0/8** | 8 | 0 | 37.4 | 16.9 | 0.00 |
| B | two_disjoint4 | WARM | **8/8** | 0 | 0 | 38.1 | 17.5 | 3.00 |

`COLD` = E301's four-oracle panel with a tie-only anchor, no warm start. `WARM` = the same
with the bounded minimal-cover warm start. `WARM3` = a three-oracle strict-majority control
with the warm start.

## Hypotheses

| Hypothesis | Verdict |
|---|---|
| H1_warm_no_false | **SUPPORTED** |
| H2_warm_liveness | **SUPPORTED** |
| H3_warm_cap_free_b | **SUPPORTED** |
| H4_warm_recovers_cold_losses | **SUPPORTED** |
| H5_warm3_captured | **SUPPORTED** |
| H6_warm_label_cost | **SUPPORTED** |
| H7_replication | **SUPPORTED** |
| H8_external_review | **BLOCKED** |

## What the run shows

1. **The cap was a cold-start problem, not a panel problem.** In E301, 88 of 96 grammar-B
   four-oracle claims failed at the first enumeration after 20 seed labels. Here WARM has
   0 grammar-B fail-closed runs across both salts. The warm start spends labels
   before exact reasoning begins, exactly as E301's next plan proposed.
2. **The trust result is unchanged.** WARM accepted 0 wrong rules. The four-oracle panel and
   tie-only anchor still convert two colluders into 2-2 ties and resolve them truthfully.
3. **Warm starting does not fix captured labels.** WARM3 (3-oracle majority, warm start)
   accepted 32 wrong rules under two decoy oracles. The defect was never the enumeration
   schedule; it was the labels. A four-oracle panel plus an independent anchor is what
   protects the result.
4. **Cost.** WARM averages 35.9 labels versus COLD 26.3 (COLD's average
   is low because many runs stop early at the cap), at 6.9% anchor queries.
5. **Replication.** The replication salt is reported separately and is part of H7.

## Limits
- constructed exact-length DNF worlds; two grammars; one decoy mutation per world
- the decoy-preserving liar is a designed adversary, not an optimal one
- the warm start uses a bounded minimal-cover heuristic (cap 800); it is not a proof
- 8 worlds per grammar per panel per salt; 128 world-panel units; 384 claims
- sound enumeration can still cap; every cap or budget stop fails closed
- truth is used only for scoring and the reported truth-in-surviving-set check
- external reviewer NOT OBTAINED; same team wrote worlds, adversary, learner and verifier
- no third-party audit; no model call; no API spend; not general intelligence
