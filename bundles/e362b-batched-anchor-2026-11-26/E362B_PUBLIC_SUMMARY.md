# E362-B — Batched Anchoring with Per-Entry Inclusion Proofs

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict: `BATCHED_ANCHOR_PROOFS`.**

E357-A anchors every lift with one live PBFT call. E362-B batches eight ledger entries into two
Merkle roots, anchors each root **once** in the live 4-replica quorum, and stores an inclusion proof
per entry. Every entry stays verifiable offline against its anchored root and the quorum receipt.

| measure | value |
|---|---|
| entries | **8** |
| live anchors | **2** (sequences 807335 / 807343) |
| anchor-call reduction | **4.0×** |
| inclusion proofs verified | **8/8** |
| tampered entry rejected | **True** |
| unreachable anchor | HTTP **0** — nothing recorded |
| model calls | **0** |

A per-action anchor is an authorization gate; a batch anchor is a periodic commitment. Batching
trades one consensus round per action for one round per batch while keeping each action
independently provable.
