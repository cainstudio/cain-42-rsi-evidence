# RPL-4 — Clean-copy replication of the audit arc

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict: `CLEAN_COPY_REPLICATION_VERIFIED` — 4/4.** The four sealed bundles were copied
to fresh temporary directories and their own standalone auditors were run under `python3 -I`.
Every auditor exited 0 and reported VALID; every Merkle root and verifier hash is recorded.

| evolution | result | tamper |
|---|---|---|
| E437-R | VALID LINEAGE_RETRACTION_AND_REBUILD_SUPPORTED | n/a |
| E439-R | VALID POST_ADMISSION_AUDIT_AND_ROLLBACK_SUPPORTED | n/a |
| E441-R | VALID PARTIAL | n/a |
| E444-R | VALID BATCH_AUDIT_DOMINATES_PER_USE | n/a |

**What this proves:** the published record re-verifies from clean copies on this host. It does not
prove the claims generalise beyond the constructed microcosms, and it is not an independent
reimplementation. `replicate.sh` is the command an outside reviewer can run.
