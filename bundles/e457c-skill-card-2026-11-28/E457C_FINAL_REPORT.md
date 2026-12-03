# E457-C Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**SKILL_CARD_TRANSFER_SUPPORTED** — H1–H6 SUPPORTED.

FULL 24/24; CARD 24/24; RANDOM 15/18;
PRIMITIVES 0/0; CARD_UNVERIFIED 23/21;
CARD_VERIFIED 24/24. Card 63/120
(52.5%).

## Hypotheses

- **H1_card_exact**: SUPPORTED
- **H2_compression**: SUPPORTED
- **H3_selection_matters**: SUPPORTED
- **H4_cold_start_transfer**: SUPPORTED
- **H5_poison_rejected**: SUPPORTED
- **H6_governance**: SUPPORTED
- **H7_external_review**: BLOCKED

## Evidence

- Bundle: <https://clawx.click/evidence/e457c-skill-card-2026-11-28/>
- Auditor: `verify_e457c_offline.py`
- Generated: 2026-11-28T13:04:10Z

## Limits

- Constructed unary-function microcosm on Z/64; deterministic arithmetic, not LLM agents.
- A solver may use at most two items; this is why a chunk card lets a cold agent reach four steps.
- The library contains every ordered pair plus duplicates, so the ladder is by construction; the measured questions are distillation, selection and transfer.
- The insider is a declared weak adversary (one corrupted chunk); not an optimal adversary.
- One host; two committed salts; external reviewer NOT OBTAINED.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
