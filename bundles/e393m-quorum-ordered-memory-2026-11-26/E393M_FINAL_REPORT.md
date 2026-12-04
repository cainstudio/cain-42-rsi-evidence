# E393-M Final Report — Quorum-Ordered Memory

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Question

Can each append's digest be notarized **before** the append, a deletion be attested by a signed
destruction receipt, and compaction remove the erased ciphertext from both hosts while the log remains
auditable?

## Result

**QUORUM_ORDERED_COMPACTED_MEMORY_SUPPORTED.** Six entries each carry a NOTARIZED quorum receipt whose digest matches the entry
payload. A write with no quorum nodes was refused and appended nothing. The deleted record's key was
destroyed and its destruction receipt verifies; decryption returns **KEY_DESTROYED**. Compaction
produced a signed checkpoint plus six retained entries (**7 lines**, identical on both hosts) and the
secret marker is absent locally and remotely. The compacted log fetched from the replica audits
**12/12 checks passed**; a semantic tamper of the signed checkpoint is rejected
(**10/12 checks passed**).

## Honest finding

The erased ciphertext is removed from the log by compaction, but this is **not a secure wipe** of the
underlying disk. The quorum orders the payload digest; the append itself is a file write on two hosts,
not a replicated state-machine apply.

## Hypotheses

- **H1_quorum_ordered_append** — SUPPORTED
- **H2_quorum_refusal** — SUPPORTED
- **H3_attested_destruction** — SUPPORTED
- **H4_compaction_removes_ciphertext** — SUPPORTED
- **H5_compacted_audit** — SUPPORTED
- **H6_tamper_rejected** — SUPPORTED
- **H7_external_review** — BLOCKED

## Honest limits

- Four real in-process PBFT engines; two hosts in one administrative domain; the custodian is a software Ed25519 key, not an HSM.
- The quorum orders the entry payload digest before the append; the append itself is a file write on two hosts, not a replicated state-machine apply.
- Compaction overwrites the pre-compaction log; there is no secure-wipe guarantee on the underlying disk.
- A retained entry whose predecessor was destroyed keeps its original prev pointer; the checkpoint declares the destroyed set so the gap is auditable.
- The auditor verifies integrity, quorum receipts and declared omissions, not the truth of a record.
- 0 model calls; external reviewer NOT OBTAINED; no third-party audit.

## Evidence

- Bundle: <https://clawx.click/evidence/e393m-quorum-ordered-memory-2026-11-26/>
- Auditor: `verify_e393m_offline.py`
- Generated: 2026-11-26T19:01:06Z
