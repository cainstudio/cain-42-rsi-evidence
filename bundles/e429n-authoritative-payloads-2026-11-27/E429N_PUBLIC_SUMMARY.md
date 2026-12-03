# E429-N — Authoritative payloads

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict: `PAYLOAD_HASH_INTEGRITY_SUPPORTED`.** The index is honest; the **signed store** lies. One or two of three
replicas serve a forged payload with the same prefix and a flipped answer.

- trust one replica: **0%** under one liar
- majority of three: **100%** with one liar, **0%** with two
- **pinned SHA-256 check: 100% with two liars**
- a full scan + hash examines **30.6** payloads; the hash check examines
  **3.0**

**The law:** integrity is a **pinned-hash** property, not a vote. A majority restores the true payload
only while honest replicas are a majority. A pinned hash accepts the true payload no matter how many
replicas lie, because the forged payload cannot match the hash. The hash cannot recreate a payload
that no replica serves; it verifies what is served.
