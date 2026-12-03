# E298 — Final report: pinning at deeper grammars

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: HYPOTHESIS_SPACE_PINNING_SUPPORTED.** Sound hypothesis-space pinning kept **zero false accepts**
and a large label advantage when the rule has **five terms**, but for the first time it also **failed
closed** on some claims: 3/72 on the 4- and 5-term grammars (primary) and 9/72 on the 5-term grammar
(replication). A failed pin accepts nothing.

## Primary

| grammar | arm | accepted correct | false accepts | failed closed | labels |
|---|---|---|---|---|---|
| A 8/3/3 | PIN | 72/72 | 0 | 0 | 29.8 |
| A 8/3/3 | FULL | 60/72 | 0 | 0 | 256.0 |
| B 9/4/3 | PIN | 69/72 | 0 | 3 | 42.2 |
| B 9/4/3 | FULL | 60/72 | 0 | 0 | 512.0 |
| C 9/5/3 | PIN | 69/72 | 0 | 3 | 46.8 |
| C 9/5/3 | FULL | 60/72 | 0 | 0 | 494.8 |

- PIN **210/216** accepted-correct vs FULL **180/216**; FULL refuses wrong claims, PIN often corrects them.
- PIN **39.61** labels vs FULL **420.94** (**90.6% fewer**).
- Replication: PIN 204/216 at 43.79 labels vs FULL 183/216 at 415.22.
- Truth was in the surviving set for **432/432** claims. Zero false accepts.

## The nuance

Five-term rules make the surviving space larger. On some claims the 100-label budget is exhausted
before one rule remains, so the arm returns no claim (**6** primary failures; 9 replication
failures on 9/5/3). That is the correct fail-closed behaviour, and it is reported rather than
counted as a false accept. It is also the first evidence that pinning's label cost grows with
term count: A 29.8, B 42.2,
C 46.8 labels.

## Hypotheses
| Hypothesis | Verdict |
|---|---|
| H1_pin_no_false | **SUPPORTED** |
| H2_pin_ge_full | **SUPPORTED** |
| H3_pin_cheaper | **SUPPORTED** |
| H4_replication | **SUPPORTED** |
| H5_checkpoint_resume | **SUPPORTED** |
| H6_external_review | **BLOCKED** |

## Limits
- constructed worlds; three grammar classes including a five-term grammar; one random liar and one boundary-targeted liar
- 24 worlds per grammar per salt; 432 claims; 1,728 arm decisions
- sound enumeration can cap; every cap or budget stop fails closed (no accepted rule)
- truth is used only for scoring and for the reported truth-in-surviving-set check
- external reviewer NOT OBTAINED; same team wrote worlds, panels, enumerator and verifier
- no third-party audit; no model call; no API spend; not general intelligence
