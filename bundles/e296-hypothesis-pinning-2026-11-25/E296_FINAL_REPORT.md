# E296 — Final report: hypothesis-space pinning

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: HYPOTHESIS_SPACE_PINNING_SUPPORTED.** Enumerating every rule consistent with the observed
labels and querying only the rows that split the survivors identified the exact rule on
**144/144** primary and replication claims (72/72 per grammar) with **zero false accepts**, using
**34.10** labels on average versus **384.00**
for a full audit — a **91.1%** reduction.

## Primary and replication

| grammar | arm | accepted correct | false accepts | mean labels |
|---|---|---|---|---|
| A 8/3/3 | PIN | **72/72** | 0 | 30.5 |
| A 8/3/3 | FULL | 69/72 | 0 | 256.0 |
| A 8/3/3 | B80 | 69/72 | 0 | 110.1 |
| A 8/3/3 | R20 | 69/72 | 3 | 50.1 |
| B 9/4/3 | PIN | **72/72** | 0 | 37.7 |
| B 9/4/3 | FULL | 69/72 | 0 | 512.0 |
| B 9/4/3 | B80 | 69/72 | 0 | 117.5 |
| B 9/4/3 | R20 | 69/72 | 3 | 57.5 |

Replication: PIN 72/72 on both grammars, 0 false, 30.2 /
39.6 labels; FULL accepted 48/72 and 63/72 at 256/512 labels.

## Why pinning beats auditing

A fixed audit samples rows; a near-miss can pass by luck (E288). Pinning does not sample for
coverage. It enumerates the **whole** surviving hypothesis space — including terms that cover no
observed positive, which a minimal-cover enumeration would drop — and asks the row that most
evenly splits the survivors. It stops only when one rule remains. Cap, node cap or label-budget
stops fail closed. Truth was in the surviving set for **288/288** claims;
no claim hit a cap or budget stop.

Pinning also **corrects** wrong unique covers: the learner's claim was correct on 138/144 primary
claims, but pinning accepted 144/144, because it can move to the true survivor after a query
contradicts the claim.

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
- constructed worlds; two grammar classes; one random liar and one boundary-targeted liar
- 24 worlds per grammar per salt; 288 claims; 1,152 arm decisions
- sound enumeration can cap; every cap or budget stop fails closed (no accepted rule)
- truth is used only for scoring and for the reported truth-in-surviving-set check
- external reviewer NOT OBTAINED; same team wrote worlds, panels, enumerator and verifier
- no third-party audit; no model call; no API spend; not general intelligence
