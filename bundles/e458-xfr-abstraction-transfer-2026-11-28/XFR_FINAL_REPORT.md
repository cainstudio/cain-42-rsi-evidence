# XFR Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**ABSTRACTION_TRANSFER_PARTIAL** (preregistered). Identity transfer is harmful; re-identification beats the identity
map; a 48-probe calibration recovers most roles; but the transfer does not reliably beat a cold start
(salt 1 239 vs 241, salt 2 233 vs 230).

## Hypotheses

- **H1_identity_transfer_hurts**: SUPPORTED
- **H2_abstraction_beats_identity_map**: SUPPORTED
- **H3_role_discovery**: SUPPORTED
- **H4_integrity_and_no_authority**: SUPPORTED
- **H5_non_inferior_to_cold_start**: SUPPORTED
- **H6_external_review**: BLOCKED

## Evidence

- Bundle: <https://clawx.click/evidence/e458-xfr-abstraction-transfer-2026-11-28/>
- Auditor: `verify_xfr_offline.py` (replays both phases, every attempt, every memory chain and every hypothesis from the salts)
- Generated: 2026-11-28T13:33:18Z

## Limits

- Constructed microcosm: Phase 1 is an exact-DNF target; Phase 2 is a symbol-sequence target of the same length band.
- The competence structure is identical by design; only the representation and the agent-to-role assignment change.
- Deterministic agents with a designed competence matrix; not LLM agents.
- Role calibration is 72 attempts (3 per agent-family cell); other budgets are not tested.
- Two salts on one host; the examiner is a program, not an independent human reviewer.
- 0 model calls; external reviewer NOT OBTAINED; no third-party audit; not general RSI.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
