# E399-R Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**CROSS_HOST_REPLICA_PROOF_SUPPORTED.** The remote host alone verified: 4/4 signatures, an intact chain and 4/4 inclusion
proofs against the quorum-committed root (sequence 1). Both hosts held the same 4
lines. A tampered entry and a truncated copy were rejected. The auditor passed
**8/8 checks passed** on the remote export and rejected a tampered one
(**6/8 checks passed**).

## Honest limits

- Two hosts in one administrative domain (local + 45.76.169.191); four real in-process PBFT engines.
- The log is appended over SSH; there is no distributed transaction across the two files.
- The proof shows membership in the committed root, not truth.
- The remote copy is fetched after the writes; a concurrent write would need a fresh root.
- 0 model calls; external reviewer NOT OBTAINED; no third-party audit.

## Evidence

- Bundle: <https://clawx.click/evidence/e399r-cross-host-proof-2026-11-26/>
- Auditor: `verify_e399r_offline.py`
- Generated: 2026-11-26T19:59:27Z
