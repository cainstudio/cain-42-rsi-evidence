# E373-D — The Cross-Process Batch Anchor

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict: `CROSS_PROCESS_BATCH_ANCHOR_SUPPORTED`.**

E368-B batched lifts inside one process. E373-D puts the batch in a **shared SQLite queue**: two OS
processes submit statement commitments, exactly one claims a batch under `BEGIN IMMEDIATE`, anchors
the batch Merkle root once in the live quorum, and writes inclusion proofs back; each process commits
its ledger row under `BEGIN IMMEDIATE`, so the chain is ordered across processes.

| measure | value |
|---|---|
| 2 processes × 4 lifts, batch 4 | **8 accepted, 2 live anchors** (sequences 812033 / 812036) |
| batch leaders | **two different processes**, one batch each |
| inclusion proofs | **8/8** recompute to their anchored root |
| receipts | **8/8** verify offline over **2** roots |
| cross-process chain | **valid**, every lift accepted after its anchor |
| unreachable anchor | **0 rows**, **4** queue errors, every submission refused |
| opt-out control | **2** lifts, **2** per-entry anchors |
| model calls | **0** |

The two serialization points are SQLite's write lock: the batch claim (one leader per batch) and the
chain insert (one order across processes).
