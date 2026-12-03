# E437-R Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**LINEAGE_RETRACTION_AND_REBUILD_SUPPORTED.** G0 admitted 36 verified two-op macros; one trusted opaque import stored a
corrupted copy of the behaviour it claimed; G1 and G2 built `12.0` descendants on
it. Under an equal sealed task set (24 clean + 24 affected per salt, 2 salts):

- NONE solved **0%** of affected tasks and kept **12.0** false usable entries.
- DELETE_ONLY solved **0%** and left **7.0** dangling descendants.
- LINEAGE removed every descendant, left **0** false usable entries, and solved **0%**.
- REBUILD solved **100%** of affected and **100%** of clean tasks, at cost **896** table evaluations.
- QUARANTINE removed false usability but kept **12.0** false records for audit.

H4's gain over lineage deletion is **100 points**. Replicated on both salts (H6).

## Evidence

- Bundle: <https://clawx.click/evidence/e437r-lineage-retraction-2026-11-27/>
- Auditor: `verify_e437r_offline.py` (re-derives the library, every task, every policy and every
  hypothesis from the revealed salts; verifies the manifest signature and file hashes)
- Generated: 2026-11-27T18:56:05Z

## Limits

- Constructed value-table microcosm (unary functions on Z/64), deterministic, not LLM agents.
- The poison is one designed opaque import with a corrupted table; not an optimal adversary.
- Tasks are 3-4 macro compositions evaluated on 24 sealed points of 64; not real-world work.
- Retraction is measured on capability and memory integrity, not wall-clock or money.
- One host; two salts; no external reviewer and no third-party audit.
- not general RSI, not AGI; AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
