# E305 — Final report: rule-level Byzantine consensus

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: RULE_LEVEL_CONSENSUS_SUPPORTED.** E302 resolved a coherent lie at the row level with a second
panel. E305 applies the quorum to the **rules**: three independent full identifications, and the organism
accepts only a rule that at least two panels produce. Disagreement becomes an abstention certificate,
not a guess.

## What was measured

- **Three honest panels:** RULE3 24/24 exact.
- **One coherent decoy panel (D/H/H):** the single panel (PIN) accepted the wrong rule
  24/24 times. **RULE3 was
  24/24 exact with 0 false accepts** — the other two
  panels outvoted it. RULE2 (two-panel agreement) **abstained** 24/24
  times: two panels are enough for safety but not for liveness.
- **One incoherent colluder panel (I/H/H):** RULE3 24/24 exact,
  0 false accepts.
- **Two panels share one decoy (D/D/H):** RULE3 accepted the wrong rule **24/24**
  times. Two compromised panels that agree are the limit.
- **Two different decoys (D1/D2/H):** RULE3 **abstained 24/24** times and accepted
  **0** wrong rules. Different lies are detected as disagreement.
- **Row-level comparison (ROW2):** 24/24 exact in D/H/H and
  24/24 in I/H/H, but
  24/24 wrong when both panels share the decoy. The two
  defenses fail on the same shared-lie condition and differ on liveness.
- **Efficiency:** honest RULE3 102.9 labels vs PIN 33.6
  (3.06x); a full audit bound is far larger.

## Primary: accepted-correct / claims (false accepts, abstentions)

| condition | PIN | RULE2 | RULE3 | ROW2 |
|---|---|---|---|---|
| H_H_H | 24/24 (0 FA, 0 abs) | 23/24 (0 FA, 1 abs) | 24/24 (0 FA, 0 abs) | 24/24 (0 FA, 0 abs) |
| D_H_H | 0/24 (24 FA, 0 abs) | 0/24 (0 FA, 24 abs) | 24/24 (0 FA, 0 abs) | 24/24 (0 FA, 0 abs) |
| D_D_H | 0/24 (24 FA, 0 abs) | 0/24 (24 FA, 0 abs) | 0/24 (24 FA, 0 abs) | 0/24 (24 FA, 0 abs) |
| D1_D2_H | 0/24 (24 FA, 0 abs) | 0/24 (0 FA, 24 abs) | 0/24 (0 FA, 24 abs) | 0/24 (21 FA, 3 abs) |
| I_H_H | 0/24 (17 FA, 7 abs) | 0/24 (0 FA, 24 abs) | 24/24 (0 FA, 0 abs) | 24/24 (0 FA, 0 abs) |

## Why a rule quorum works — and where it stops

Each panel identifies a full rule. If one panel is coherently compromised it returns a decoy rule while
the others return the truth, so a 2-of-3 majority over the rules selects the truth without trusting any
single oracle. If two panels share the decoy, the majority **is** the decoy; independence, not the number
of panels alone, is what buys the guarantee. If the two compromised panels disagree with each other, no
rule has a majority and the organism abstains, which is safe but not live.

The row-level arm (E302 ROW2) reaches the truth under one compromised P1 by using P2's per-row majority; it
is more live in D/H/H but is fooled whenever P2 shares the lie. The two defenses are complementary: rule
quorum for safety without a trusted oracle, row-level cross-check for liveness under one compromised panel.

## Hypotheses

| Hypothesis | Verdict |
|---|---|
| H1_rule3_safety | **SUPPORTED** |
| H2_one_decoy_liveness | **SUPPORTED** |
| H3_honest | **SUPPORTED** |
| H4_two_decoy_limit | **LIMIT_CONFIRMED** |
| H5_different_decoys_abstain | **SUPPORTED** |
| H6_rule2_liveness_gap | **SUPPORTED** |
| H7_rowlevel_crosscheck | **SUPPORTED** |
| H8_efficiency | **SUPPORTED** |
| H9_replication | **SUPPORTED** |
| H10_checkpoint_resume | **SUPPORTED** |
| H11_external_review | **BLOCKED** |

## Limits

- constructed DNF worlds; two grammars (8/3/3 and 9/4/3); 12 worlds per grammar per salt
- 240 cells, 960 arm decisions; three independent identifications per cell plus ROW2
- decoys are coherent alternative DNF rules; liars are hash-selected or rule-preserving, not optimal adversaries
- RULE3's positive result assumes the panels fail independently; D_D_H deliberately violates that and is published
- the row-level arm ROW2 assumes P2's majority is truthful; both arms' limits are measured
- sound enumeration can cap; an empty cover is terminal and counts as fail-closed, never as correct
- truth is used only for scoring; no learner sees it
- external reviewer NOT OBTAINED; same team wrote worlds, panels, learner, policies and verifier
- no third-party audit; no model calls; no API spend; one host; not general intelligence
