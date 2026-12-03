# HDO Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**HANDOFF_DIVIDEND_SUPPORTED** (preregistered; H1–H6 SUPPORTED, H7 external review BLOCKED).

- Exact handoff: **21.38 / 21.60** solved at **48** experiments.
- No handoff: **12.88 / 12.35** at **72**.
- Hash only: **12.88 / 12.35**; 8-of-64 summary: **0.00 / 0.00**.
- Churn: exact **21.38 / 21.60**; no handoff **12.88 / 12.35**.
- Forged: trusted **0.00 / 0.00**; verified **12.88 / 12.35**.
- Single stage only: **0** solved.
- Memory: 48 signed stage records; the exact arm replays; chain, tenant, replay, tamper and no-authority probes pass.

## Hypotheses

- **H1_handoff_dividend**: SUPPORTED
- **H2_exact_state_required**: SUPPORTED
- **H3_churn**: SUPPORTED
- **H4_verify_the_handoff**: SUPPORTED
- **H5_budget_and_both_stages**: SUPPORTED
- **H6_governance**: SUPPORTED
- **H7_external_review**: BLOCKED

## Evidence

- Bundle: <https://clawx.click/evidence/e464-hdo-handoff-dividend-2026-11-28/>
- Auditor: `verify_hdo_offline.py` (re-derives every permutation, task, arm and hypothesis from the revealed salts)
- Generated: 2026-11-28T16:27:43Z

## Limits

- Constructed two-stage permutation microcosm; experiments are exact compositions, not LLM agents.
- Stage success is a Bernoulli draw from the committed salt; the specialist competences are declared.
- The exact handoff is a full 64-value state; the hash/summary arms are designed to be lossy.
- The forged handoff is a declared weak adversary; the verified arm re-runs stage 1 at the receiver's lower competence.
- Two salts on one host; external reviewer NOT OBTAINED; not general RSI.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
