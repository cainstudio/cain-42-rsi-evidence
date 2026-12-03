# OSR Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**OPEN_SET_ROUTING_SUPPORTED** (preregistered). With the roster opening and shrinking, open-set routing solves
**861 / 829** of 1,000 Phase-2 tasks against CLOSED **718 / 669**,
TRUST **691 / 669**, STATIC **652 / 636**, COLD **827 / 798**, and an
oracle upper bound of **870 / 851**. The unseen family is admitted to the true
specialist by a 12-probe round ({'A6': 12, 'A7': 0} / {'A6': 10, 'A7': 0}), and the retired agent is detected
after **3 / 3** refusals and recalibrated.

## Hypotheses

- **H1_open_beats_closed**: SUPPORTED
- **H2_open_beats_trust**: SUPPORTED
- **H3_open_beats_static**: SUPPORTED
- **H4_newcomer_admitted_and_used**: SUPPORTED
- **H5_retirement_bounded**: SUPPORTED
- **H6_integrity_and_no_authority**: SUPPORTED
- **H7_external_review**: BLOCKED

## Evidence

- Bundle: <https://clawx.click/evidence/e461-osr-open-set-routing-2026-11-28/>
- Auditor: `verify_open_offline.py` (re-derives the world from the salts, replays all six policies, every probe,
  admission, retirement, memory chain, hypothesis and the verdict)
- Generated: 2026-11-28T14:32:30Z

## Limits

- Constructed microcosm: four known exact-DNF families and one unseen six-term family.
- A task outcome is a deterministic competence draw from the committed salt; the study measures routing, not solver quality.
- Deterministic agents with a declared competence matrix; not LLM agents; competence is not learned.
- A3's retirement and the A6/A7 roster change are designed; the newcomer's identity is recoverable only by probing.
- The UCB constant, the 12-probe admission round, the 8-of-12 bar and the 3-refusal limit are fixed design parameters.
- Two salts on one host; the examiner is a program, not an independent human reviewer.
- 0 model calls; external reviewer NOT OBTAINED; no third-party audit; not general RSI.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
