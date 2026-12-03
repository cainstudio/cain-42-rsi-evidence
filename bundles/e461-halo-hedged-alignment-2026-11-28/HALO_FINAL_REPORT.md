# HALO Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**HEDGED_ALIGNMENT_SUPPORTED** (preregistered). At a scarce budget the posterior-predictive hedge solves
**265/273** of 576 against **256/247** for a fixed-probe commit,
**211/130** for abstaining, and **117/113** for a cold
start, at **92.3%/90.4%** of the oracle. The gain is concentrated
on the 9 missions whose one-round probe is ambiguous, and there is no measurable
tax on the missions it settles.

## Hypotheses

- **H1_posterior_hedge_beats_commit**: SUPPORTED
- **H2_better_when_ambiguous**: SUPPORTED
- **H3_no_tax_when_separated**: SUPPORTED
- **H4_beats_abstaining**: SUPPORTED
- **H5_beats_cold**: SUPPORTED
- **H6_threshold_robustness**: SUPPORTED
- **H7_integrity_and_no_authority**: SUPPORTED
- **H8_reported_context**: REPORTED
- **H9_external_review**: BLOCKED

## Evidence

- Bundle: <https://clawx.click/evidence/e461-halo-hedged-alignment-2026-11-28/>
- Auditor: `verify_halo_offline.py` (replays both phases, the 24-assignment posterior, the probe and its ambiguity
  label, all eleven policies, every attempt, every governed-memory entry and every hypothesis)
- Generated: 2026-11-28T15:11:33Z

## Limits

- Constructed microcosm: tasks are length-f symbol sequences; success is a Bernoulli draw from a declared competence matrix.
- Deterministic agents with a designed matrix (0.55 / 0.07 / 0.09), not LLM agents; 0 model calls.
- The Phase-1 world is the identity assignment; Phase 2 permutes the four specialists across the families per mission.
- The probe is one attempt per specialist-family cell per round; the ambiguity threshold is 1.2 nats of posterior odds.
- The Phase-1 prior is tempered with 8 pseudo-observations per cell; other strengths are not tested.
- Two salts on one host; the examiner is a program, not an independent human reviewer.
- Not general RSI; external reviewer NOT OBTAINED; no third-party audit.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
