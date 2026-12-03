# E458-P Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**CAUSE_SET_PROVENANCE_SUPPORTED** — H1–H6 SUPPORTED.

Mean cause set **4.0 / 4.0** of 48; replay **24/24**;
minimal **24/24**; random reproduction **0.0 / 0.0**;
cross-agent **24/24**; poison wins **24/24**;
poison rejected **24/24**; verified **24/24**.

## Hypotheses

- **H1_sufficient_minimal**: SUPPORTED
- **H2_compression**: SUPPORTED
- **H3_selection**: SUPPORTED
- **H4_cross_agent**: SUPPORTED
- **H5_poison**: SUPPORTED
- **H6_governance**: SUPPORTED
- **H7_external_review**: BLOCKED

## Evidence

- Bundle: <https://clawx.click/evidence/e458p-cause-set-2026-11-28/>
- Auditor: `verify_e458p_offline.py`
- Generated: 2026-11-28T13:23:22Z

## Limits

- Constructed scored-record microcosm; deterministic arithmetic, not LLM agents.
- The eligibility quorum is four, so a candidate's minimal support includes four of its records; the measured questions are sufficiency, minimality, selection, cross-agent composition and poison.
- The decision is a mean score with a fixed tie-break; it is not a trained model.
- The insider is a declared weak adversary (three false 100-score records on the weakest candidate).
- One host; two committed salts; external reviewer NOT OBTAINED.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
