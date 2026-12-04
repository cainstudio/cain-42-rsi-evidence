# REAL — a real workload on the governed memory and enforcement boundary

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Data:** the host's real Traefik traffic database, **3,398,811 HTTP records**, day 2026-11-28.
Client IPs are salted hashes and **`ip_hash` was never selected** (checked). This is **operational data, not customer PII**.

**Boundary:** the production `cain.mcp_proxy.MCPTransparentInterceptor` (default-deny), with a **single-use JIT capability** per call.

| | |
|---|---|
| governed reads | **8** (4 analysts × 2 aggregates), 0 denied on the allowed path |
| independent recomputation | **4/4 exact matches** |
| memory | 8 signed, hash-chained entries; chain valid **True** |
| model calls | **0** |

**Negative controls on the real boundary:**
- `db.dump` (unlisted tool) → **REQUIRE_APPROVAL** (not allowed).
- a request naming `ip_hash` was **allowed by the boundary** and **refused by the tool** (`FORBIDDEN_COLUMN`) — proving the boundary authorizes a tool, not its arguments, so the tool must enforce its own scope.
- a replayed JIT capability: first **[True, 'JIT_CAPABILITY_CONSUMED']**, second **[False, 'JIT_CAPABILITY_ALREADY_CONSUMED replay_blocked']**.

## What is real and what is not

**Real:** the data (3.4M production records), the boundary module, the JIT consumption, the memory chain, the aggregates.
**Not claimed:** this is not a customer engagement and contains no customer's private data; it is one real workload on real operational data. No third-party audit.
