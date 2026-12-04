# E396-R Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**REPLICATED_APPLY_CUSTODIAN_SUPPORTED.** Four replicas applied the same four quorum-ordered entries and ended with identical
heads. A failure on one replica refused the write and left every replica unchanged. The custodian
destroyed the first record's key on a signed owner request, refused to unwrap afterwards, verified the
attestation, and still unwrapped a retained key; a wrong-signer request was refused. The auditor
passed **11/11 checks passed** on a clean export and rejected a tampered replica
(**8/11 checks passed**).

## Honest limits

- Four real in-process PBFT engines; four replica apply logs in one process, not a distributed state machine across hosts.
- The custodian is a software Ed25519/AES key service, not an HSM; its key is in process memory.
- Destruction removes the wrapped key; the ciphertext remains in the replica logs (key-level erasure).
- The auditor verifies signatures, chains, quorum receipts and the custodian log, not the truth of a record.
- 0 model calls; external reviewer NOT OBTAINED; no third-party audit.

## Evidence

- Bundle: <https://clawx.click/evidence/e396r-replicated-apply-2026-11-26/>
- Auditor: `verify_e396r_offline.py`
- Generated: 2026-11-26T19:12:27Z
