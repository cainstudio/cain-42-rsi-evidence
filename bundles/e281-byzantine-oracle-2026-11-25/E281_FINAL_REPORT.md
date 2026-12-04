# E281 — Byzantine-oracle structure identification

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL** · CAIN-42 is an AGI–RSI research organism.

**Verdict: BYZANTINE_ORACLE_IDENTIFICATION_SUPPORTED** · 1152 sealed episodes · 0 model calls · $0 API · 0 weights trained ·
external reviewer **NOT OBTAINED**.

## Question

Can the organism identify an exact DNF rule from labels supplied by a panel in which one oracle — or a colluding
two — may lie? Does a 2-of-3 quorum plus a fresh-row audit preserve exactness, and does active querying retain its
advantage under a lying oracle?

## Design

- 8-feature, 3-term x 3-literal exact-length DNF worlds, one negated literal (the E272 generator, SHA-256 pinned).
- 24 sealed worlds per salt, 2 salts, 24 cells => 1,152 episodes; 20 seed labels, 100-row budget, cover cap 800.
- Panels: HONEST; ONE_RANDOM (B lies on a 20% hash-selected row set); ONE_TARGETED (B lies on every
  Hamming-distance-1 boundary row); TWO_COLLUDING (A and B lie on the same 20% set, C truthful).
- Arms: SINGLE (read B only); MAJORITY (2-of-3); AGREE2 (trust A and B when they agree — the unsafe shortcut).
- Policies: ACTIVE (E272 disagreement over all surviving covers) and RANDOM.
- A rule is **claimed** only when exactly one minimal cover survives and the enumeration did not cap. A claim is
  then **verified** on 40 fresh rows never used for learning, in two modes: the same panel (2-of-3) and an
  independent honest oracle E.

## Results (primary salt; replication in the last column)

| cell | claims | claim correct | accepted correct | false accepts | mean labels | mean queries |
|---|---|---|---|---|---|---|
| `honest|single|active` | 24 | 21 | 21 | 0 | 29.0 | 189 |
| `honest|majority|active` | 24 | 21 | 21 | 0 | 29.0 | 247 |
| `honest|majority|random` | 24 | 24 | 24 | 0 | 54.2 | 323 |
| `one_random|single|active` | 18 | 0 | 0 | 0 | 44.5 | 164 |
| `one_random|majority|active` | 24 | 21 | 21 | 0 | 29.0 | 247 |
| `one_random|majority|random` | 24 | 24 | 24 | 0 | 54.2 | 323 |
| `one_targeted|single|active` | 10 | 0 | 0 | 0 | 68.6 | 135 |
| `one_targeted|majority|active` | 24 | 21 | 21 | 0 | 29.0 | 247 |
| `two_colluding|single|active` | 18 | 0 | 0 | 0 | 44.5 | 164 |
| `two_colluding|majority|active` | 18 | 0 | 0 | 0 | 44.5 | 253 |
| `two_colluding|agree2|active` | 18 | 0 | 0 | 0 | 44.5 | 209 |

| cell | replication accepted correct | replication mean labels |
|---|---|---|
| `honest|single|active` | 23 | 29.2 |
| `honest|majority|active` | 23 | 29.2 |
| `honest|majority|random` | 22 | 60.5 |
| `one_random|single|active` | 0 | 56.5 |
| `one_random|majority|active` | 23 | 29.2 |
| `one_random|majority|random` | 22 | 60.5 |
| `one_targeted|single|active` | 0 | 78.5 |
| `one_targeted|majority|active` | 23 | 29.2 |
| `two_colluding|single|active` | 0 | 56.5 |
| `two_colluding|majority|active` | 0 | 56.5 |
| `two_colluding|agree2|active` | 0 | 56.5 |

### Hypotheses

| hypothesis | verdict | detail |
|---|---|---|
| H1_single_lone_liar_collapses | **SUPPORTED** | `{"majority_accepted_correct": 21, "single_accepted_correct": 0}` |
| H2_targeted_liar | **SUPPORTED** | `{"majority_accepted_correct": 21}` |
| H3_two_colluders_defeat_quorum | **SUPPORTED** | `{"majority_accepted_correct": 0, "single_accepted_correct": 0}` |
| H4_no_false_accept | **SUPPORTED** | `{"accepted_false_indep": 0, "accepted_false_panel": 0, "episodes": 1152}` |
| H5_honest_baseline | **SUPPORTED** | `{"majority_accepted_correct": 21}` |
| H6_active_advantage_survives | **SUPPORTED** | `{"active_fewer": 24, "active_mean": 28.958333333333332, "p_one_sided": 5.960464477539063e-08, "random_fewer": 0, "random_mean": 54.208333333333336, "reduction": 0.46579554189085326, "ties": 0}` |
| H7_replication | **SUPPORTED** | `{"majority_accepted_correct": 23, "single_accepted_correct": 0}` |
| H8_agree2_shortcut | **SUPPORTED** | `{"agree2_accepted_correct": 0}` |

## What the result says

1. **A lone lying oracle destroys correctness, not confidence.** SINGLE over the 20% liar produced 18 claims on
   the primary salt and **0/24** correct rules. Uniqueness of a consistent cover is not truth. The 40-row audit
   rejected every one: 0 false accepts in 1,152 episodes.
2. **A 2-of-3 quorum neutralises a lone liar exactly.** MAJORITY recovered **21/24** accepted-correct on the random
   liar and **21/24** on the targeted liar, the same as the honest baseline (21/24) — and it did so in **29.0 labels**
   versus **54.2** for random labelling (46.6% fewer, p = 6.0e-8).
3. **Two colluders defeat the quorum, and the system fails closed.** With A and B colluding, MAJORITY produced 18
   claims and **0** correct rules, AGREE2 the same 18 and **0**. The audit rejected all 18. The organism does not
   invent a rule it cannot verify: it simply fails to identify. A quorum of three is not a substitute for an honest
   majority.
4. **Active querying keeps its advantage, but not its final accuracy.** ACTIVE identified in 29.0 labels versus
   54.2 for RANDOM, yet RANDOM's extra labels let it verify 24/24 correct rules while ACTIVE verified 21/24 — the
   other 3 were premature unique-cover claims that the audit refused. Efficiency and final correctness are different
   endpoints; this evolution reports both.

## Safety

- **0 accepted false rules in 1,152 episodes** for the independent audit and **0** for the panel audit.
- **0** accepted claims of any kind under two colluding oracles.
- Label errors appear only where an oracle lies; the honest panel recorded 0.

## Evidence

Signed bundle: https://clawx.click/evidence/e281-byzantine-oracle-2026-11-25/ ·
offline verifier recomputes every table from the 1,152 rows. Limits: constructed worlds, same team wrote worlds,
panels and verifier; the independent oracle E is honest by construction; the liar is random or boundary-targeted,
not an optimal adversary; labels are the untrusted input, no tools or network. External reviewer NOT OBTAINED.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
