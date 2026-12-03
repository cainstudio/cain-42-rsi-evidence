# E313 — Final report: the escalation ladder

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: ESCALATION_LADDER_SUPPORTED.** E305/E309 always pay for three panels and counterexample
resolution. E313 uses free runtime information — whether the first panel ever split 2-1 — to decide
whether the expensive path is needed at all.

## What was measured

- **Honest labels (H/H/H):** the ladder never escalated (0/16)
  and cost **31.38** labels versus **31.38** for PIN and
  96.8 for always-three RULE3.
- **One decoy (D/H/H):** the single panel accepted the wrong rule 16/16
  times. The ladder escalated 16/16 times and was
  **16/16 exact**.
- **Two shared decoys (D/D/H):** RULE3 accepted the wrong rule 16/16
  times; the ladder escalated 16/16 times and was
  **16/16 exact with
  0 false accepts**.
- **Two different decoys (D1/D2/H):** the ladder was
  16/16 exact with
  0 false accepts.
- **Incoherent colluder (I/H/H):** the ladder was 16/16 exact.
- **Resolver shares the lie (D/D/H/P4DECOY):** the ladder accepted **16/16** wrong
  rules — the measured limit, unchanged from E309.

## Primary: accepted-correct / claims (false accepts, escalations)

| condition | PIN | RULE3 | CASCADE |
|---|---|---|---|
| H_H_H | 16/16 (0 FA, esc 0) | 16/16 (0 FA, esc 0) | 16/16 (0 FA, esc 0) |
| D_H_H | 0/16 (16 FA, esc 16) | 15/16 (0 FA, esc 16) | 16/16 (0 FA, esc 16) |
| D_D_H | 0/16 (16 FA, esc 16) | 0/16 (16 FA, esc 16) | 16/16 (0 FA, esc 16) |
| D1_D2_H | 0/16 (16 FA, esc 16) | 0/16 (0 FA, esc 16) | 16/16 (0 FA, esc 16) |
| I_H_H | 0/16 (11 FA, esc 16) | 16/16 (0 FA, esc 16) | 16/16 (0 FA, esc 16) |
| D_D_H_P4DECOY | 0/16 (16 FA, esc 16) | 0/16 (16 FA, esc 16) | 0/16 (16 FA, esc 16) |

## Why the ladder works

The first panel's answers are either unanimous or contain a 2-1 row. A unanimous run is indistinguishable
from an honest one in every regime tested, so accepting it costs one identification. A 2-1 row is a free
warning: the ladder then buys two more identifications and uses E309's disagreement rows to resolve the
rules. The expensive path is paid for only on the runs that show evidence of corruption.

## Hypotheses

| Hypothesis | Verdict |
|---|---|
| H1_ladder_safety | **SUPPORTED** |
| H2_ladder_liveness | **SUPPORTED** |
| H3_cheap_when_honest | **SUPPORTED** |
| H4_signal_fires | **SUPPORTED** |
| H5_resolver_lie_limit | **LIMIT_CONFIRMED** |
| H6_replication | **SUPPORTED** |
| H7_checkpoint_resume | **SUPPORTED** |
| H8_external_review | **BLOCKED** |

## Limits

- constructed DNF worlds; grammars A 8/3/3 (12 worlds per salt) and B 9/4/3 (4 worlds per salt)
- 192 cells and 576 arm decisions; three identifications per cell are computed for the study, but CASCADE's reported cost counts only the panels it would actually query
- the escalation signal is a 2-1 row observed by P1; a decoy that never disagrees is indistinguishable from honest
- the resolver panel is assumed to have at most one Byzantine oracle; D/D/H/P4DECOY violates that and is published
- decoys are coherent alternative DNF rules; not an optimal adversary
- enumeration is capped and fails closed; truth is used only for scoring
- external reviewer NOT OBTAINED; same team wrote worlds, panels, learner, ladder and verifier
- no third-party audit; no model calls; no API spend; one host; not general intelligence
