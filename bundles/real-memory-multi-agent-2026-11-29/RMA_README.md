# RMA — many agents, one governed memory, on real source

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

The owner's core claim, on **real third-party code** instead of a constructed microcosm. Four agents
each read **only their own shard** of 240 real scikit-learn Python files (4,971,689 bytes) through the production
`MCPTransparentInterceptor` with a **single-use JIT capability**. Every fact (top-level definitions and
name uses, parsed from the real AST) is written to **one** Ed25519-signed, SHA-256 hash-chained memory.

A query asks where a symbol is defined **and** which file in a different shard uses it, so no single
shard holds both halves.

| arm | solved / 48 |
|---|---|
| ISOLATED (own shard only, better of its two agents) | **0** |
| **SHARED (one governed memory)** | **48** |
| ALL_CONTENT (one agent reads all 240 files) | **48** |

The memory removes the content boundary on real files: partial agents answer what none of them could
answer alone. The same-content control also answers everything — **parity**, so this is access to
content, not a higher ceiling.

**Boundary:** `/etc/shadow` refused (`TENANT_WIDE requires quorum`); a replayed JIT capability refused
(`ALREADY_CONSUMED`). 0 model calls.
