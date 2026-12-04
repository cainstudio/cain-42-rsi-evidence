# LSE — the registry lease: a lease bounds staleness; healing decides what survives

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: `REGISTRY_LEASE_SUPPORTED`.** QRG decides *who may admit*; a lease decides *for how long*;
healing decides *what survives*. On a partition the minority's lease expires. If it keeps admitting,
it looks live and the heal has to reconcile.

| regime | capture | votes | minority availability | stale admissions | discarded on heal |
|---|---|---|---|---|---|
| QUORUM | 2% | 48 | 0% | 0 | 0 |
| LEASE | 2% | 48 | 0% | 0 | 0 |
| STALE_LEASE | 92% | 96 | 100% | 48 | 0 |
| HEAL_DEDUPE | 0% | 4 | 100% | 0 | 48 |


- **Quorum and lease** admit only the majority side: **48** votes, **2% / 5%** capture.
- **A stale lease** counts both sides: **96** votes, **92% / 85%**, with **48** admissions after expiry.
- **The bug looks available:** a minority colony is unavailable under quorum and lease (**0%**) but the stale lease reports it live (**100%**). Availability is not safety.
- **Healing must reconcile:** a heal dedupe discards **48** stale assignments and collapses the count to **4**; the lease has nothing to discard.

**0 model calls**, $0 API, two committed salts, four regimes, 40 worlds each.

## The law

**A lease bounds staleness; healing decides what survives.** A quorum decides who may admit, a lease
for how long, and a reconciliation what to keep. A stale side can look available and be wrong.

## Limits

Constructed microcosm; the lease is modelled in rounds; the partition is a fixed split, not a network;
the minority's honest work is not modelled; external reviewer **NOT OBTAINED**.
