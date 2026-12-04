# EVG Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**BOUNDED_MEMORY_EVICTION_SUPPORTED** (preregistered). A bounded store forgets: LRU solves **17/16** of 32
against **32/32** unbounded, and it forgets the *past*, retaining
**16** of the last two generations' tasks and
**1** of the first two. The regression gate solves
**21/21** (+4 /
+5 over LRU) by keeping the accumulated capability, and pays on the
frontier: **2/1** generation-4 tasks against
**8/8**. Freezing at capacity stops at **16/16**;
trusting a signed false behaviour also stops at **16/16**.

## Hypotheses

- **H1_bounded_memory_forgets**: SUPPORTED
- **H2_gate_beats_recency_on_accumulated_capability**: SUPPORTED
- **H3_gate_retains_old_generations**: SUPPORTED
- **H4_the_frontier_is_the_price**: SUPPORTED
- **H5_freezing_stagnates**: SUPPORTED
- **H6_unverified_admission_fills_the_store**: SUPPORTED
- **H7_integrity_and_no_authority**: SUPPORTED
- **H8_reported_context**: REPORTED
- **H9_external_review**: BLOCKED

## Evidence

- Bundle: <https://clawx.click/evidence/e464-evg-bounded-memory-2026-11-28/>
- Auditor: `verify_evg_offline.py` (replays the permutation world, the partition, every proposal stream, all eight
  policies, every checkpoint, every governed-memory entry and every hypothesis)
- Generated: 2026-11-28T18:52:06Z

## Limits

- Constructed permutation microcosm on Z/64: a macro is a composition of two of eight base permutations; a task is a two-macro composition.
- Deterministic arithmetic, not LLM agents; the proposal stream, the 12 useful macros per generation and the 16 distractors are designed.
- The eviction policies are five fixed heuristics plus an unbounded and a freeze control; other policies are not tested.
- A task is solvable iff both of its macros' exact behaviours are in the store; partial credit is not modelled.
- Two salts on one host; the examiner is a program, not an independent reviewer.
- Not general RSI; external reviewer NOT OBTAINED; no third-party audit.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
