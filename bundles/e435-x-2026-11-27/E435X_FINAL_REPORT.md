# E435-X Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**REAL_PROCESS_LIFECYCLE_SUPPORTED.** Rows 16/16; distinct PIDs 4/4; kill partial rows 0/0; deleted-primary reader refused True/True; rebuild 16/16 and 24/24 solved; truncation chain True/True and pinned-head True/True; certificate True/True.

## Hypotheses
- H1_concurrent_writers: **SUPPORTED**
- H2_kill_mid_write: **SUPPORTED**
- H3_deletion_and_rebuild: **SUPPORTED**
- H4_truncation_blind: **SUPPORTED**
- H5_erasure_certificate: **SUPPORTED**
- H6_external_review: **BLOCKED**

## Evidence
- Bundle: <https://clawx.click/evidence/e435-x-2026-11-27/>
- Auditor: `verify_e435x_offline.py`
- Generated: 2026-11-27T18:35:05Z

## Limits
- Constructed value-algebra microcosm; deterministic arithmetic, not LLM agents; 0 model calls.
- One host; SQLite WAL; the kill is SIGKILL of a process inside an open write.
- The primary deletion is a file unlink; the rebuild uses the agents' private field macros.
- External reviewer NOT OBTAINED; not general RSI.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
