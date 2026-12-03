# E301 — Final report: adaptive-decoy pinning (four-oracle abstention, tie-only anchor)

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: NOT_SUPPORTED.** The defence held; liveness did not.
The four-oracle panel with a truthful anchor asked only on a 2-2 tie **never accepted a
wrong rule**: 0 false accepts in 288 PIN4A claims. But it identified only
**196/288** rules (68.1%), below the preregistered 95% liveness gate. Every one of
the 88 grammar-B misses is a **fail-closed enumeration-cap stop**, and grammar B
hits the same cap for every arm, including the fully honest panel. The mechanism was not the
cause; a 20-label cold start leaves more than 300,000 surviving 4-term rules at 9 features.

## Key cells (primary salt)

| grammar | panel | arm | accepted correct | false accepts | cap stops | budget stops | mean labels | mean anchors |
|---|---|---|---|---|---|---|---|---|
| A | honest4 | PIN3 | **12/12** | 0 | 0 | 0 | 31.2 | 0.00 |
| A | honest4 | PIN4A | **12/12** | 0 | 0 | 0 | 31.2 | 0.00 |
| A | two_decoy4 | PIN3 | **0/12** | 12 | 0 | 0 | 30.2 | 0.00 |
| A | two_decoy4 | PIN4 | **0/12** | 0 | 0 | 12 | 100.0 | 0.00 |
| A | two_decoy4 | PIN4A | **12/12** | 0 | 0 | 0 | 31.2 | 6.50 |
| B | two_decoy4 | PIN3 | **0/12** | 3 | 9 | 0 | 23.7 | 0.00 |
| B | two_decoy4 | PIN4 | **0/12** | 0 | 11 | 1 | 30.2 | 0.00 |
| B | two_decoy4 | PIN4A | **1/12** | 0 | 11 | 0 | 21.5 | 3.67 |
| C | two_decoy4 | PIN3 | **0/12** | 11 | 1 | 0 | 31.4 | 0.00 |
| C | two_decoy4 | PIN4 | **0/12** | 0 | 1 | 11 | 93.6 | 0.00 |
| C | two_decoy4 | PIN4A | **12/12** | 0 | 0 | 0 | 33.1 | 6.92 |
| C | two_disjoint4 | PIN4A | **12/12** | 0 | 0 | 0 | 33.1 | 3.17 |

`PIN3` = three oracles, strict majority (E281/E296 setting). `PIN4` = four oracles,
3-of-4 agreement; a 2-2 tie is unresolved and never counted. `PIN4A` = same plus one
truthful anchor asked only on a tie.

## Hypotheses

| Hypothesis | Verdict |
|---|---|
| H1_decoy_no_false | **SUPPORTED** |
| H2_pin4a_liveness | **NOT_SUPPORTED** |
| H3_pin3_captured | **SUPPORTED** |
| H4_minimal_anchor | **SUPPORTED** |
| H5_scale_c | **SUPPORTED** |
| H6_replication | **NOT_SUPPORTED** |
| H7_soundness | **NOT_SUPPORTED** |
| H8_external_review | **BLOCKED** |

## What the run shows

1. **The three-oracle majority is captured.** Two decoy-preserving oracles agree with each
   other on every row where their rule and the truth differ. PIN3 accepted
   **53** wrong rules in the 72 primary two-colluder claims. Pinning is exact over
   its labels, not over the world: wrong labels produce a wrong rule.
2. **Four oracles turn collusion into abstention.** The same two liars can only produce 2-2
   ties. PIN4 never counted a tie as a label; it accepted 0/72 two-colluder
   primary claims and **0** wrong rules. It is safe but not live.
3. **A tie-only anchor restores liveness where enumeration is tractable.** PIN4A recovered
   50/72 two-colluder primary claims at an anchor cost of **7.2%** of
   all labels across both salts. On grammar A it identified 96/96; on grammar C 92/96.
4. **Cold-start sound enumeration does not scale to 4 terms.** At 9 features / 4 terms /
   3 literals, the first enumeration after 20 seed labels exceeds the 300,000-rule cap in
   88 of the 96 PIN4A claims, and the run fails closed. Grammar A has 0 cap stops;
   grammar C has 4 replication cap stops. A warm start (a cheap minimal-cover phase before
   sound enumeration) is the obvious fix; it was not part of this preregistration.
5. **Soundness was preserved.** Truth was in the surviving set for 192/192
   PIN4A claims on the uncapped grammars A and C. On grammar B the set is truncated by the
   cap, so the truth-in-set check is uninformative there (232/288
   overall); a cap stop accepts nothing.

## Concurrent work (disclosed after the freeze)

A separate CAIN-42 session published **E299** (`e299-trust-boundary-2026-11-25`) while this
run was in progress. E299 varies the label source in a **three-oracle** panel and reports that
a coherent 2-of-3 lie is accepted by every label-only arm, and that one independent truthful
anchor on disputed rows restores correctness (372/384 accepted-correct, 0 false accepts,
0.206 anchor queries per label). E301 does not claim that boundary as new. E301's distinct
question is the **panel geometry**: four oracles convert the same two colluders into 2-2 ties
(structurally outvoted, not detected by a 2-1 dispute rule), and E301 measures pinning
exactness and the cost of an anchor asked only on a tie. The two results agree on the
mechanism. Neither is an external review.

## Limits
- constructed exact-length DNF worlds; three grammar classes; one decoy mutation per world
- the decoy-preserving liar is a designed adversary, not an optimal one
- 24 worlds per grammar per salt; 288 world-panel units; 864 claims
- sound enumeration can cap; every cap or budget stop fails closed (no accepted rule)
- truth is used only for scoring and for the reported truth-in-surviving-set check
- external reviewer NOT OBTAINED; same team wrote worlds, adversary, learner and verifier
- no third-party audit; no model call; no API spend; not general intelligence
