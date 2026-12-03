# E314 — Final report: verifying the unanimity shortcut

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: UNANIMOUS_PATH_VERIFIED.** E313 accepts a unanimous first panel at one identification's
cost, so a fully captured panel is invisible. E314 checks every row that unanimous claim relied on with an
independent fallible 2-of-3 panel; on a mismatch it rejects or escalates.

## What was measured

- **Unanimous capture (U):** LADDER accepted the decoy **15/16**
  times. **VERIFY rejected every one** (16/16 abstentions) and
  **VERIFY_ESC recovered 16/16 exact**.
- **Honest labels:** VERIFY cost **63.38** and VERIFY_ESC **63.38** against
  **95.44** for always-three (cap 71.58) and 32.19 for PIN.
- **One decoy and shared decoys:** both verification arms matched the ladder and recovered the truth
  (16/16 and
  16/16).
- **The verifier's own lie (U_AUD_LIE):** both verification arms accepted the decoy
  (16/16 and 16/16)
  — the measured limit.

## Primary: accepted-correct / claims (false accepts)

| condition | PIN | RULE3 | LADDER | VERIFY | VERIFY_ESC |
|---|---|---|---|---|---|
| H | 16/16 (0 FA) | 16/16 (0 FA) | 16/16 (0 FA) | 16/16 (0 FA) | 16/16 (0 FA) |
| U | 0/16 (15 FA) | 16/16 (0 FA) | 0/16 (15 FA) | 0/16 (0 FA) | 16/16 (0 FA) |
| D | 0/16 (16 FA) | 16/16 (0 FA) | 16/16 (0 FA) | 16/16 (0 FA) | 16/16 (0 FA) |
| D_D_H | 0/16 (16 FA) | 0/16 (16 FA) | 16/16 (0 FA) | 16/16 (0 FA) | 16/16 (0 FA) |
| U_AUD_LIE | 0/16 (16 FA) | 16/16 (0 FA) | 0/16 (16 FA) | 0/16 (16 FA) | 0/16 (16 FA) |

## Why the check works

A unanimous decoy returns the decoy rule's labels for every row the cheap path relied on. An independent
2-of-3 panel whose majority is truthful contradicts that label on the rows where the decoy differs from
truth, so one check is enough to reject the claim; the check stops at the first mismatch. VERIFY abstains;
VERIFY_ESC escalates and recovers the truth at the cost of the full path. The check is not a proof: if the
verifying panel shares the lie, it confirms the decoy, which is the published limit.

## Hypotheses

| Hypothesis | Verdict |
|---|---|
| H1_verify_safety | **SUPPORTED** |
| H2_unanimous_capture | **SUPPORTED** |
| H3_honest_cost | **SUPPORTED** |
| H4_auditor_lie_limit | **LIMIT_CONFIRMED** |
| H5_replication | **SUPPORTED** |
| H6_checkpoint_resume | **SUPPORTED** |
| H7_external_review | **BLOCKED** |

## Limits

- constructed DNF worlds; grammars A 8/3/3 (12 worlds per salt) and B 9/4/3 (4 per salt)
- 160 cells and 800 arm decisions; three identifications are computed per cell for the study, but VERIFY and VERIFY_ESC report only the checks and panels their policy would actually use
- the verifier is a 3-oracle panel with at most one Byzantine oracle; the shared-lie condition violates that and is published
- a unanimous decoy is undetectable without a check; E314 prices the check, it does not remove the need for an independent label source
- decoys are coherent alternative DNF rules; not an optimal adversary
- enumeration is capped and fails closed; truth is used only for scoring
- external reviewer NOT OBTAINED; same team wrote worlds, panels, learner, ladder, verifier and checker
- no third-party audit; no model calls; no API spend; one host; not general intelligence
