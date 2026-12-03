# CGO Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**CURRICULUM_GOVERNED_RSI_SUPPORTED** (preregistered). One governed memory plus a reachability-aware curriculum reaches
24/24 sealed cross-shard tasks against
6/5 for random exploration,
0/0 for isolated agents and
0/0 for an impossible-first policy.
The unverified arm admits a signed false solve and loses sealed capability
(22/23 against
24/24 when the claim is recomputed).

## Compounding curve (UNLOCK)

- salt 1: [5, 16, 24]
- salt 2: [3, 19, 24]

## Hypotheses

- **H1_curriculum_beats_random**: SUPPORTED
- **H2_curriculum_near_ceiling**: SUPPORTED
- **H3_shared_beats_isolated**: SUPPORTED
- **H4_compounding**: SUPPORTED
- **H5_poison_is_detected**: SUPPORTED
- **H6_integrity_and_no_authority**: SUPPORTED
- **H7_external_review**: BLOCKED

## Evidence

- Bundle: <https://clawx.click/evidence/cgo-curriculum-organism-2026-11-28/>
- Auditor: `verify_curriculum_offline.py` (recomputes the whole campaign from the revealed salts and verifies every memory chain)
- Generated: 2026-11-28T15:03:02Z

## Limits

- Constructed microcosm: affine maps on Z/101; deterministic arithmetic, not LLM agents.
- The curriculum is a designed heuristic (one-step unlock gain); it is not a learned neural policy.
- Sealed tasks are drawn from the same generator family as the pool (length-6 words over the same six primitives) and are disjoint from the pool.
- Two salts on one host; the examiner is a program, not an independent human reviewer.
- Memory is local SQLite (WAL); a single host is not a distributed guarantee.
- The insider is a declared weak adversary (one false signed solve), not an optimal adversary.
- 0 model calls; external reviewer NOT OBTAINED; no third-party audit; not general RSI.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
