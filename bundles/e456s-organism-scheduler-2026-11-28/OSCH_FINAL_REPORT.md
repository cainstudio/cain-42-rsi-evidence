# OSCH Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**ORGANISM_SCHEDULER_SUPPORTED** (preregistered). The colony's learned scheduler solved
**245** and **247** of 288 tasks (oracle
282 / 281); uniform allocation solved
104 / 103. The memory carries the
improvement across missions, and an unverified signed claim is worse than no memory.

## Hypotheses

- **H1_scheduler_beats_uniform**: SUPPORTED
- **H2_oracle_recovery**: SUPPORTED
- **H3_family_routing**: SUPPORTED
- **H4_memory_carries_adaptation**: SUPPORTED
- **H5_claim_boundary**: SUPPORTED
- **H6_integrity_and_no_authority**: SUPPORTED
- **H7_unverified_memory_worse_than_none**: SUPPORTED
- **H8_commit_beats_ucb1**: SUPPORTED
- **H9_external_review**: BLOCKED

## Evidence

- Bundle: <https://clawx.click/evidence/e456s-organism-scheduler-2026-11-28/>
- Auditor: `verify_osch_offline.py` (replays every attempt, every memory entry and every hypothesis from the salts)
- Generated: 2026-11-28T12:41:00Z

## Limits

- Constructed exact-DNF microcosm: a task is solved iff the proposal is exactly the target rule.
- Deterministic agents with family-specific proposal accuracy; not LLM agents.
- Agent competence is a designed matrix; the scheduler must discover it, but the matrix is the ground truth.
- The insider's claims are a declared weak adversary (inflate one agent); not an optimal adversary.
- The audit sample is a fixed 25% of claims; other rates are not tested here.
- Two salts on one host; the examiner is a program, not an independent human reviewer.
- 0 model calls; external reviewer NOT OBTAINED; no third-party audit; not general RSI.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
