# E433-E Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**ERASURE_PROOF_BOUNDARY_SUPPORTED.** KEEP 24/24; TOMBSTONE 17/13; TAIL proof True; MIDDLE proof False; MUTATE proof False; COMMIT certificate True, content False.

## Hypotheses
- H1_keep: **SUPPORTED**
- H2_tombstone: **SUPPORTED**
- H3_truncation_blind: **SUPPORTED**
- H4_middle_and_mutation: **SUPPORTED**
- H5_commit_delete: **SUPPORTED**
- H6_external_review: **BLOCKED**

## Evidence
- Bundle: <https://clawx.click/evidence/e433-e-2026-11-27/>
- Auditor: `verify_e433e_offline.py`
- Generated: 2026-11-27T18:14:08Z

## Limits
- Constructed value-algebra microcosm; deterministic arithmetic, not LLM agents; 0 model calls.
- Erasure is a SQL delete or payload mutation, not a disk wipe.
- The pre-commitment root is a SHA-256 over the stored entry hashes, held in the report.
- One host; two salts; external reviewer NOT OBTAINED; not general RSI.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
