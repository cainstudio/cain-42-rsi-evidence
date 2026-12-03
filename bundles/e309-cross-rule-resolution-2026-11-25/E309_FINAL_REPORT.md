# E309 — Final report: counterexample-guided cross-rule resolution

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: CROSS_RULE_RESOLUTION_SUPPORTED.** E305 abstained when independent identifications produced
different rules; its shared-decoy and different-decoy conditions were limits. E309 uses the disagreement:
a row where two candidate rules differ is a counterexample to at least one of them. A fourth fallible
3-oracle panel answers that row; contradicted candidates are eliminated.

## What was measured

- **Two shared decoys (D/D/H):** E305's RULE3 accepted the wrong rule
  24/24 times. **DIFF was
  24/24 exact with
  0 false accepts**, using **1.000** P4 queries on average.
- **Two different decoys (D1/D2/H):** RULE3 abstained 24/24
  times; **DIFF was 24/24 exact with
  0 false accepts**, using **1.708** queries.
- **No regression:** H/H/H, D/H/H and I/H/H DIFF was 24/24,
  24/24 and 24/24 exact, 0 false accepts.
- **The resolver's own lie is the limit:** when the fourth panel shares the decoy, DIFF accepted
  **24/24** wrong rules (`LIMIT_CONFIRMED`).
- **Cost:** resolution used **1.00** and **1.71** queries against
  **104** and **105** identification labels — a few counterexamples,
  not another identification.

## Primary: accepted-correct / claims (false accepts, abstentions)

| condition | PIN | RULE3 | DIFF |
|---|---|---|---|
| H_H_H | 24/24 (0 FA, 0 abs) | 24/24 (0 FA, 0 abs) | 24/24 (0 FA, 0 abs) |
| D_H_H | 0/24 (24 FA, 0 abs) | 23/24 (0 FA, 1 abs) | 24/24 (0 FA, 0 abs) |
| D_D_H | 0/24 (24 FA, 0 abs) | 0/24 (24 FA, 0 abs) | 24/24 (0 FA, 0 abs) |
| D1_D2_H | 0/24 (24 FA, 0 abs) | 0/24 (0 FA, 24 abs) | 24/24 (0 FA, 0 abs) |
| I_H_H | 0/24 (15 FA, 9 abs) | 23/24 (0 FA, 1 abs) | 24/24 (0 FA, 0 abs) |
| D_D_H_P4DECOY | 0/24 (23 FA, 1 abs) | 0/24 (23 FA, 1 abs) | 0/24 (24 FA, 0 abs) |

## Why one query can settle a disagreement

Each candidate is a full rule. If two candidates differ on a row, an answer from an independent 2-of-3
majority contradicts at least one of them and it is removed. With two candidates, one query leaves one;
with three, at most two queries leave one. The method is **counterexample-guided**: it spends labels only
where the hypotheses disagree, not on the whole trace. It needs a fourth label source whose majority is
truthful (at most one Byzantine oracle); when that source shares the lie, the resolver has no
counterexample and can be fooled — the measured limit.

## Hypotheses

| Hypothesis | Verdict |
|---|---|
| H1_shared_lie_recovered | **SUPPORTED** |
| H2_different_lies_recovered | **SUPPORTED** |
| H3_no_regression | **SUPPORTED** |
| H4_resolution_is_cheap | **SUPPORTED** |
| H5_shared_p4_lie_limit | **LIMIT_CONFIRMED** |
| H6_replication | **SUPPORTED** |
| H7_checkpoint_resume | **SUPPORTED** |
| H8_external_review | **BLOCKED** |

## Limits

- constructed DNF worlds; two grammars (8/3/3 and 9/4/3); 12 worlds per grammar per salt
- 288 cells, 864 arm decisions; three identifications plus P4 resolution queries
- P4 is assumed to have at most one Byzantine oracle; the stress condition violates that and is published
- candidate rules are the accepted rules of panels that reached a claim; a panel that failed closed contributes none
- a row where candidates differ is a counterexample to at least one; the resolver stops at one survivor or the query cap
- decoys are coherent alternative DNF rules; not an optimal adversary
- enumeration is capped and fails closed; truth is used only for scoring
- external reviewer NOT OBTAINED; same team wrote worlds, panels, learner, resolver and verifier
- no third-party audit; no model calls; no API spend; one host; not general intelligence
