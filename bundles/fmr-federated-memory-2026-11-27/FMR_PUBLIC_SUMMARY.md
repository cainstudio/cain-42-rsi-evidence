# FMR — The privacy boundary of the governed-memory superorganism

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: `NOT_SUPPORTED`.** Five of six hypotheses held (H1–H5). The limit test
(H6) was mis-specified: it included r = 32, where the whole shard is revealed, so it returned
NOT_CONFIRMED and the preregistered verdict is therefore NOT_SUPPORTED. The corrected limit is
recorded as exploratory and is unchanged by that label.

Eight data owners each hold **32 labelled rows** of the same 5-literal rule and never export a raw
row. The governed memory admits only signed per-candidate error counts plus a Merkle commitment.
No single owner can identify the rule — its shard leaves **23** (salt 1) and
**16** (salt 2) candidates consistent, and four passes over the same 32 rows do not
help. The pooled signed counts identify it **exactly on both salts**, matching the raw-pool oracle.

This is the first study in the line where the colony's advantage is **structural**: a single agent
cannot have the same content, because the content is non-exportable by construction.

- An under-reporting owner flips the winner on **both salts** (lie of **9** rows).
- Auditing at the law's **r95 = 31 of 32** rows per shard detects it and
  excluding it restores exactness — a **96.9%** privacy cost.
- A stronger lie of 8 rows needs only **r95 = 9** rows
  (**28.1%**): the price is set by how few rows the
  liar must touch.
- **Limit:** a pure over-report is **not detectable** by row sampling at r<=32 (measured). Closing
  that hole needs a proof of correct computation, not a sample.

**32** signed records; **8** owners; **1792** candidates;
**0** raw rows in the memory; **0 model calls**, $0 API.

## Limits

Constructed 5-literal DNF microcosm; deterministic arithmetic, not LLM agents; privacy is a property
of the admissible objects, not an OS sandbox; the audit is blind to over-reporting; rows revealed are
a privacy cost; two salts on one host; **not general RSI**; external reviewer **NOT OBTAINED**.
