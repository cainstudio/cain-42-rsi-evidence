# E374-L — The Leased Queue

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict: `LEASED_QUEUE_CRASH_RECOVERY_SUPPORTED`.**

E373-D's batch claim had no lease: a dead leader left its batch claimed forever. E374-L adds a lease
and reclaims an expired batch with the **same batch_id and the same commitments**, so the Merkle
root is identical — recovery creates no second commitment.

| arm | accepted | batches | reclaimed | attempts |
|---|---|---|---|---|
| leader killed after claim | **8** | 2 | **4** | 2 |
| leader killed after anchor | **8** | 2 | **4** | 2 |
| healthy leader | **8** | 2 | **0** | 1 |

All three arms: **8/8** inclusion proofs, **8/8** receipts offline, 2 roots, one valid chain,
8 distinct commitments. The quorum may see the re-anchored digest twice; no second commitment is
created.
