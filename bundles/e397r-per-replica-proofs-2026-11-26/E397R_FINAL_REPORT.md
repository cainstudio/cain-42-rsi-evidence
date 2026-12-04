# E397-R Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**PER_REPLICA_INCLUSION_SUPPORTED.** Four replicas held identical signed entries; the Merkle root over the four entry
hashes was notarized (sequence 1). All 16 inclusion proofs
recomputed to the committed root, one replica verified alone, a changed entry failed its proof, a
missing entry removed its proof, and the auditor passed **10/10 checks passed** on the clean
export and rejected a tampered replica (**8/10 checks passed**).

## Honest limits

- Four in-process replicas and four real in-process PBFT engines; not a multi-host deployment.
- The proof shows an entry belongs to the committed Merkle root; it does not prove the entry is true.
- The root is notarized once for the four entries; a changing replica needs a fresh root.
- A missing entry removes its own proof; availability of other entries is unaffected.
- 0 model calls; external reviewer NOT OBTAINED; no third-party audit.

## Evidence

- Bundle: <https://clawx.click/evidence/e397r-per-replica-proofs-2026-11-26/>
- Auditor: `verify_e397r_offline.py`
- Generated: 2026-11-26T19:28:02Z
