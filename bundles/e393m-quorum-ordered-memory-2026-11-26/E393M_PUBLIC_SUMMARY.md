# E393-M — Quorum-Ordered Memory

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict: `QUORUM_ORDERED_COMPACTED_MEMORY_SUPPORTED`.**

Each append's digest is **notarized before the append**; a deletion destroys the per-record key and
emits an **attested destruction receipt**; **compaction** rewrites the log with a signed checkpoint
and drops the erased entry, so the ciphertext is gone from both hosts.

| measure | value |
|---|---|
| quorum-ordered appends | **6/6** with NOTARIZED receipts, payload digests match |
| quorum refusal | status **503**, **0** appended |
| destruction | receipt verifies; key gone; **KEY_DESTROYED** |
| compaction | **7** lines on both hosts, identical; marker absent both |
| audit (compacted, from replica) | **12/12 checks passed** |
| tamper of the signed checkpoint | **10/12 checks passed** (rejected) |
| model calls | **0** |
