# E459-C Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**CONTRAST_SET_EXPLANATION_SUPPORTED** — H1–H7 SUPPORTED.

Contrast **8.0 / 8.0** of 48; cause **4.0 / 4.0**;
sufficient **24/24**; minimal **24/24**;
random reproduction **0.0 / 0.0**;
cross-agent **24/24**; contrast > cause **24/24**;
poison wins **24/24**; poison rejected **24/24**;
verified **24/24**.

## Hypotheses

- **H1_sufficient_minimal**: SUPPORTED
- **H2_compression**: SUPPORTED
- **H3_selection**: SUPPORTED
- **H4_cross_agent**: SUPPORTED
- **H5_pairwise_costs_more**: SUPPORTED
- **H6_poison**: SUPPORTED
- **H7_governance**: SUPPORTED
- **H8_external_review**: BLOCKED

## Evidence

- Bundle: <https://clawx.click/evidence/e459c-contrast-set-2026-11-28/>
- Auditor: `verify_e459c_offline.py`
- Generated: 2026-11-28T13:41:13Z

## Limits

- Constructed scored-record microcosm; deterministic arithmetic, not LLM agents.
- The contrast set preserves the pairwise comparison between the winner and the runner-up; it is greedy-minimal, not proven minimum.
- The eligibility quorum is four, so both sides need four records; pairwise evidence therefore costs about twice the winner's cause set.
- The insider is a declared weak adversary (three false 100-score records on the weakest candidate).
- One host; two committed salts; external reviewer NOT OBTAINED.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
