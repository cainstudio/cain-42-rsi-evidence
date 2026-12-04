# GMR Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**GOVERNED_MISSION_RECEIPT_SUPPORTED** (preregistered). The ladder is identical on both salts:
L4 24/24/24, L8 0/24/24, L12 0/0/24. Full receipt verifier: 9/9 attacks rejected
on both salts. Chain-only verifier misses exactly `truncate_tail` and `alter_plan_length`.

## Hypotheses

- **H1_capability_ladder**: SUPPORTED
- **H2_receipt_completeness**: SUPPORTED
- **H3_chain_only_insufficiency**: SUPPORTED
- **H4_verified_admission_load_bearing**: SUPPORTED
- **H5_governance**: SUPPORTED
- **H6_replication**: SUPPORTED
- **H7_external_review**: BLOCKED

## The attack table

| class | full verifier | chain-only |
|---|---|---|
| truncate_tail | rejected | ACCEPTED |
| drop_middle | rejected | rejected |
| reorder_steps | rejected | rejected |
| substitute_step_detail | rejected | rejected |
| flip_vote_outcome | rejected | rejected |
| change_action_commit | rejected | rejected |
| replay_step_from_other_mission | rejected | rejected |
| forge_step_signature | rejected | rejected |
| alter_plan_length | rejected | ACCEPTED |

## Cost

- receipt checks: 76 and 76
- re-execution operations: 152,921 and 157,438
- ratios: 0.000497 and 0.000483

## Evidence

- Bundle: <https://clawx.click/evidence/gmr-governed-mission-receipt-2026-11-28/>
- Auditor: `verify_gmr_offline.py` (imports no CAIN code; re-derives the receipts, the
  attack table, every memory row, the ladder and every hypothesis from the shipped rows)
- Generated: 2026-11-28T12:41:42Z

## Limits

- Constructed value-algebra microcosm (Z/64, eight fixed two-op motifs); deterministic arithmetic, not LLM agents.
- Capability is measured on six probe inputs per task; arithmetic collapse lets a few short programs reproduce some longer tasks (reported, not hidden).
- The libraries are complete closures per generation, so the ladder is by construction; the measured question is the governed path (verification, votes, receipts) and its attacks.
- Two salts on one host; the attack suite is a designed set of nine classes, not an optimal adversary.
- External reviewer NOT OBTAINED; no third-party audit; not general RSI.
- AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
