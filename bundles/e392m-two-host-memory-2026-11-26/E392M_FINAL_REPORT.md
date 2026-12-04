# E392-M Final Report — Two-Host Governed Memory

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Question

Can the shared-memory log itself be appended to two hosts on every write, sealed in the PBFT quorum,
audited from the independent replica, and encrypted so that destroying a per-record key makes a
deleted value unrecoverable?

## Result

**TWO_HOST_ENCRYPTED_MEMORY_SUPPORTED.** Both hosts held identical **11-line** logs (10 writes +
1 tombstone). The final head was notarized (sequence **1**, NOTARIZED) and
equals the receipt digest. The log fetched from **45.76.169.191** audited **10/10 checks passed**.
A bogus line on the remote log was detected and the replica restored. The export carries ciphertext
only. Destroying the first record's key made it **KEY_DESTROYED**, the marker is absent from both
hosts and the key store, the tombstone targets the prior entry hash, and a retained record still
decrypts.

## Honest finding

Erasure is **key-level**: the ciphertext remains in the append-only log, unrecoverable without the
destroyed per-record key. **True byte-level erasure needs compaction and is not claimed.** A host that
kept a copy of the key could still decrypt; key custody is not solved.

## Hypotheses

- **H1_two_host_replication** — SUPPORTED
- **H2_quorum_seal** — SUPPORTED
- **H3_independent_replica_audit** — SUPPORTED
- **H4_divergence_detected** — SUPPORTED
- **H5_encrypted_at_rest** — SUPPORTED
- **H6_true_erasure** — SUPPORTED
- **H7_external_review** — BLOCKED

## Honest limits

- Two hosts in the same administrative domain (local + 45.76.169.191); the quorum is four real in-process PBFT engines, not the WAN cluster.
- The log is a JSONL file appended over SSH; a write is accepted only if both appends succeed, but there is no distributed transaction across the two files.
- Erasure is at the key level: the per-record data key is destroyed and the ciphertext is not scrubbed from the log. True byte-level erasure needs key rotation and compaction and is not claimed.
- The key store is a JSON file on both hosts; a host that kept a copy of the key could still decrypt. Key custody is not solved.
- The auditor proves integrity and quorum binding, not the truth of a record.
- 0 model calls; external reviewer NOT OBTAINED; no third-party audit.

## Evidence

- Bundle: <https://clawx.click/evidence/e392m-two-host-memory-2026-11-26/>
- Auditor: `verify_e392m_offline.py`
- Generated: 2026-11-26T18:45:56Z
