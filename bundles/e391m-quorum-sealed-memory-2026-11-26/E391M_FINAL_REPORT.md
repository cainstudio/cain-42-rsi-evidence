# E391-M Final Report — Quorum-Sealed Shared Memory

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Question

Can a governed shared-memory service seal its tenant chain head in the PBFT quorum, let a standalone
auditor replay the exported chain from a clean copy, require signed read grants, enforce retention,
and prove a deletion with an append-only tombstone?

## Result

**QUORUM_SEALED_MEMORY_PROOFS_SUPPORTED.** Both the pre-deletion and final heads were notarized (sequences
1 / 2) and verify offline. The
standalone auditor passed **8/8** on a clean copy and **rejected** a tampered export. A read without
a grant and a wrong-tenant grant were refused; a valid grant read. Retention hid the two zero-window
records while the chain kept 20. The deletion left a tombstone targeting the prior entry hash; the
chain grew to 21 and 18 records remained visible.

## Honest finding

Deletion here is **logical redaction**: the original entry stays in the append-only log, hidden by a
tombstone. True erasure needs encryption keys and is not claimed.

## Hypotheses

- **H1_quorum_seal** — SUPPORTED
- **H2_auditor_verifies** — SUPPORTED
- **H3_read_grants** — SUPPORTED
- **H4_retention** — SUPPORTED
- **H5_deletion_proof** — SUPPORTED
- **H6_tamper_detected** — SUPPORTED
- **H7_external_review** — BLOCKED

## Honest limits

- In-process PBFT quorum (four real engines), not the live WAN cluster; the memory log is one SQLite file on one host.
- Deletion is an append-only tombstone (logical redaction): the original entry remains in the log, hidden by the tombstone. True erasure needs encryption keys and is not claimed.
- Read grants are signed by a study grantor key; real identity/KMS is not solved.
- Retention hides expired records from the service view; the chain keeps them for the auditor.
- The auditor verifies signatures, the hash chain and the quorum receipt; it does not prove the truth of a record.
- 0 model calls; external reviewer NOT OBTAINED; no third-party audit.

## Evidence

- Bundle: <https://clawx.click/evidence/e391m-quorum-sealed-memory-2026-11-26/>
- Verifier/auditor: `verify_e391m_offline.py`
- Generated: 2026-11-26T18:28:05Z
