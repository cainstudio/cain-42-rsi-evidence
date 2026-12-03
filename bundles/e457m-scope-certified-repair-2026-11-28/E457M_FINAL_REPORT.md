# E457-M Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**SCOPE_CERTIFIED_REPAIR_SUPPORTED** (preregistered; H1–H6 SUPPORTED, H7 external review BLOCKED).

- Exact recovery: **impossible** (closure A7, target odd); exact arm **0**; abstention recorded.
- Behavioural repair: **27/35** and **28/35**; oracle **28/28**.
- Scope frontier: all tasks on 2–4 inputs, 6/7 and 7/7 on 5 inputs, **0/7 on 6 inputs**.
- Parity proof: **0** even behaviours agree on any 6-subset (7 subsets, 2,520 even permutations).
- No overclaim by the scoped arm; the blind arm overclaims 29 and 27.
- Memory is the mechanism: primitive-only 3/21 and 6/21 vs 20/21 and 21/21.
- Governance: chain valid, tenant scoped, no authority from memory, tamper detected; 4-PID drill valid.

## Hypotheses

- **H1_scope_frontier**: SUPPORTED
- **H2_memory_is_the_mechanism**: SUPPORTED
- **H3_scope_certificate**: SUPPORTED
- **H4_exact_impossible**: SUPPORTED
- **H5_capability_restored**: SUPPORTED
- **H6_governance**: SUPPORTED
- **H7_external_review**: BLOCKED

## Evidence

- Bundle: <https://clawx.click/evidence/e457m-scope-certified-repair-2026-11-28/>
- Auditor: `verify_e457m_offline.py` (re-derives every task from the revealed salts)
- Generated: 2026-11-28T13:23:27Z

## Limits

- Constructed S7 microcosm; deterministic arithmetic, not LLM agents.
- Exact recovery is impossible by parity in this colony; the study measures behavioural repair, not identity.
- A repair agrees with the lost action only on the inputs it is certified for; outside that scope it is a different permutation.
- Tasks are subsets of 7 points chosen from the salts; a task is solved iff every point in its subset maps correctly.
- The depth-6 budget leaves one 5-input subset unreached on at least one salt; that residual is reported.
- Two salts on one host; no external reviewer; not general RSI.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
