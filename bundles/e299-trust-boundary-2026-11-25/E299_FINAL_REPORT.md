# E299 — Final report: the trust boundary of exact identification

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: NOT_SUPPORTED.** The mechanism was confirmed; the strict numeric rule was not.
E296/E298 showed that hypothesis-space pinning is exact when labels are honest or a single oracle lies.
E299 holds the learner, enumerator and audits fixed and changes only **who the labels come from**.

## What was confirmed

- **Benign label sources** (honest, one liar, a boundary liar, two disjoint liars): PIN
  248/256 and ANCHOR 248/256
  accepted-correct, **0 false accepts**. The misses are fail-closed runs, not wrong rules.
- **An incoherent 2-of-3 collusion is not automatically safe.** PIN accepted a wrong rule
  **42** times in 64 claims and **0** correct rules: a 20% corruption can still be
  covered by another rule in the grammar.
- **A coherent 2-of-3 lie is never caught by label-only verification.** On the 64 coherent claims, PIN
  accepted 63 and **every one was wrong (63)**; FULL
  56/56 wrong, B80 56/56 wrong,
  R20 57/57 wrong. **No arm accepted a correct rule under the coherent lie.**
- **One minimal truthful anchor, asked only on disputed rows, was correct on every accepted claim:**
  ANCHOR **372/384 accepted-correct, 0 false accepts**,
  12 fail-closed. On the colluding panel it was asked
  0.206 times per learning label; on honest labels
  it was never needed (ANCHOR 35.5 labels vs PIN
  35.5).

## Why the preregistered verdict is NOT_SUPPORTED

H3 required **each** label-only arm to accept the wrong rule on >= 90% of the coherent claims on **each**
salt. PIN met it (63/64), but the audits did not: FULL
56/64, B80 56/64,
R20 57/64. The reason is **claim availability, not detection**: when the
learner did not reach a unique cover inside the 100-label budget it produced no claim, and an audit of no
claim accepts nothing. The same fail-closed budget effect made H7 miss on the replication salt's benign
cells. The pre-registered rule is applied as written; relabelling it after seeing the data would be
exactly the failure E162/E165 warn about.

This is the honest reading: **whenever a label-only method made an accepted claim under a coherent lie, it
was wrong (PIN 63/63, FULL 56/56,
B80 56/56, R20 57/57); whenever it
was not fooled, it had failed to make a claim, not caught the lie.**

## Primary: accepted-correct / claims (false accepts)

| panel | PIN | ANCHOR | FULL | B80 | R20 |
|---|---|---|---|---|---|
| honest | 32/32 (0 FA) | 32/32 (0 FA) | 28/32 (0 FA) | 28/32 (0 FA) | 28/32 (3 FA) |
| one_random | 32/32 (0 FA) | 32/32 (0 FA) | 28/32 (0 FA) | 28/32 (0 FA) | 28/32 (3 FA) |
| one_targeted | 32/32 (0 FA) | 32/32 (0 FA) | 28/32 (0 FA) | 28/32 (0 FA) | 28/32 (3 FA) |
| two_colluding | 0/32 (23 FA) | 32/32 (0 FA) | 0/32 (0 FA) | 0/32 (0 FA) | 0/32 (0 FA) |
| two_coherent | 0/32 (31 FA) | 32/32 (0 FA) | 0/32 (27 FA) | 0/32 (27 FA) | 0/32 (27 FA) |
| two_disjoint | 32/32 (0 FA) | 32/32 (0 FA) | 28/32 (0 FA) | 28/32 (0 FA) | 28/32 (3 FA) |

## All 384 claims, coherent and colluding panels

| panel | arm | accepted | correct | wrong | fail-closed |
|---|---|---|---|---|---|
| two_coherent | PIN | 63 | 0 | 63 | 1 |
| two_coherent | ANCHOR | 62 | 62 | 0 | 2 |
| two_coherent | FULL | 56 | 0 | 56 | 0 |
| two_coherent | B80 | 56 | 0 | 56 | 0 |
| two_coherent | R20 | 57 | 0 | 57 | 0 |
| two_colluding | PIN | 42 | 0 | 42 | 22 |
| two_colluding | ANCHOR | 62 | 62 | 0 | 2 |
| two_colluding | FULL | 0 | 0 | 0 | 0 |
| two_colluding | B80 | 0 | 0 | 0 | 0 |
| two_colluding | R20 | 0 | 0 | 0 | 0 |

## Why the boundary is where it is

A coherent lie is a **different rule in the same grammar**. The labels it returns are exactly the labels an
honest world following that rule would return, so no function of the labels can reject it. This is the
information-theoretic limit of label-only verification. An incoherent lie is not always safe either: a 20%
corruption can occasionally be covered by a different <=K-term rule, and then pinning accepts it
(42 cases here). Exactness is a property of the **label source**, not of the search.

The fix that works is structural, not statistical: one **independent truthful anchor** consulted only when
the panel is not unanimous. It is truthful **by construction** here; a real deployment still needs a verifier
outside the panel (E282/E287/E291).

## Efficiency on honest labels

PIN 35.5 labels vs FULL 384.0
(90.8% fewer).

## Soundness bookkeeping

- truth in the surviving set, PIN: 252/384;
- truth in the surviving set, ANCHOR: 378/384;
- PIN false accepts by panel: {"honest": 0, "one_random": 0, "one_targeted": 0, "two_colluding": 42, "two_coherent": 63, "two_disjoint": 0};
- failed-closed rows are counted as `failed`, never as false accepts and never as correct.

## Hypotheses

| Hypothesis | Verdict |
|---|---|
| H1_benign_label_sources | **SUPPORTED** |
| H2_incoherent_collusion_breaks_soundness | **LIMIT_CONFIRMED** |
| H3_coherent_collusion_defeats_label_only_verification | **NOT_CONFIRMED** |
| H4_minimal_anchor_restores_exactness | **SUPPORTED** |
| H5_anchor_is_cheap | **SUPPORTED** |
| H6_pin_efficient_honest | **SUPPORTED** |
| H7_replication | **NOT_SUPPORTED** |
| H8_checkpoint_resume | **SUPPORTED** |
| H9_external_review | **BLOCKED** |

## Limits

- constructed DNF worlds; two grammars (8/3/3 and 9/4/3); 16 worlds per grammar per salt; 384 claims
- liars are hash-selected (20% rows), boundary-targeted, or a different DNF rule; not an optimal adversary
- the anchor is truthful by construction; a real deployment needs a verifier outside the panel (E287)
- sound enumeration can cap; every cap or budget stop fails closed (no accepted rule)
- truth is used only for scoring; the learner never sees it
- external reviewer NOT OBTAINED; same team wrote worlds, panels, learner, anchor policy and verifier
- no third-party audit; no model calls; no API spend; loopback single host; not general intelligence
