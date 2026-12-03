# TRB Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**TIEBREAK_CAPTURE_SUPPORTED**. Capture rate and true accuracy (s1/s2): FIRST 100%/100% and 0.785/0.779;
LAST 100%/100% and 0.744/0.742;
RANDOM 92%/100% and 0.772/0.763;
CONFIRM 0%/0% and 1.000/1.000; ORACLE 1.000/1.000.

## Hypotheses

- **H1_deterministic_tiebreak_captured**: SUPPORTED
- **H2_random_tiebreak_often_captured**: SUPPORTED
- **H3_fresh_confirmation_resolves_the_tie**: SUPPORTED
- **H4_ties_are_not_evidence**: SUPPORTED
- **H5_integrity_and_no_authority**: SUPPORTED
- **H6_external_review**: BLOCKED

## Evidence

- Bundle: <https://clawx.click/evidence/trb-tiebreak-capture-2026-11-28/>
- Auditor: `verify_trb_offline.py` (rebuilds the truth, clones, ties and all five policies over 2 salts × 12 worlds; verifies
  the manifest, file hashes/Merkle, salt commitments, every memory chain/signature and every agent claim)
- Generated: 2026-11-28T20:57:25Z

## Limits

- Constructed microcosm: one 3-term DNF truth, twenty honest candidates, nineteen capturer clones that match the 12 public exam rows.
- The capturer spends the 12 exam queries to learn the labels; that cost is not priced.
- The clones differ from the truth on 22-28% of the other rows; other clone constructions are not tested.
- Tie-break policies are fixed (index, reverse index, one committed hash, full confirmation); adaptive tie-breaks are not tested.
- Two salts x 12 worlds on one host; the examiner is a program, not an independent human reviewer.
- 0 model calls; external reviewer NOT OBTAINED; no third-party audit; not general RSI.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
