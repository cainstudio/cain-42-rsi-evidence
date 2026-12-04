# QRG — the quorum run registry: at most one side of a partition may admit

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: `QUORUM_RUN_REGISTRY_SUPPORTED`.** GBD's global registry is one host's promise; a partition
that never merges is two worlds. QRG replicates the registry to N nodes and admits a run only when Q
distinct nodes confirm it is unseen. Two disjoint admitting partitions are then impossible.

| mode | healthy capture | partition capture | votes | minority availability |
|---|---|---|---|---|
| SINGLE | 0% | 92% | 96 | 100% |
| WEAK | 0% | 92% | 96 | 100% |
| QUORUM3 | 0% | 12% | 48 | 0% |
| QUORUM5 | 0% | 12% | 48 | 0% |


- **Healthy:** every mode admits each run once — **4** votes, **0%** capture.
- **Partition:** weak and single admission count both sides — **96** votes, **92% / 85%** capture. A 2-of-3 or 3-of-5 quorum admits only the majority side — **48** votes, **12% / 0%**.
- **Availability is the price:** a colony on the minority side can promote under weak admission (**100%**) but not under a majority quorum (**0%**).
- **The guarantee:** at most one side admits — double admission **0** under quorum, **1** under weak. Not that the majority side is safe: it still captures in a few percent of worlds.
- **The drill:** a real 3-node registry gives **3 acks** for a fresh run, **0** for a duplicate, and **1 (<2)** for a one-node minority.

**0 model calls**, $0 API, two committed salts, four strengths, two scenarios, 40 worlds each.

## The law

**At most one side of a partition may admit.** A majority quorum makes split-brain impossible because
the quorums intersect; the price is that a minority side cannot promote at all. Quorum admission is a
liveness trade, not a free guarantee.

## Limits

Constructed microcosm; the nodes are real SQLite files on one host; the partition is a fixed split of
nodes and roots, not a network; availability is reported per side; external reviewer **NOT OBTAINED**.
