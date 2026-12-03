# E408-R Public Summary — Governed Shared-Memory Multi-Agent Bounded RSI

- **Verdict:** `GOVERNED_SHARED_MEMORY_RSI_SUPPORTED` · **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
- **Setup:** 4 specialist OS-process agents + 1 Byzantine insider share one Ed25519-signed, SHA-256 hash-chained SQLite WAL governed memory across 4 bounded RSI generations on 48 independent worlds (5,760 sealed events across 2 pre-committed blind salts).
- **Sealed accuracy (primary / replication):**
  - `GOVERNED_SHARED_MEMORY`: **99.83% / 99.58%** (0 poisoned clauses admitted)
  - `GOVERNED_NO_COUNTEREXAMPLES`: **89.72% / 87.26%**
  - `ISOLATED_AGENTS`: **62.50% / 61.74%**
  - `UNGOVERNED_SHARED_MEMORY`: **54.24% / 52.40%** (96 poisoned clauses admitted)
  - `SINGLE_GENERALIST` (4x compute, unpartitioned, no Mallory): **71.39% / 72.01%**
- **Security & governance:** 16/16 cryptographic & authority-firewall probes passed; 192/192 per-generation authority-firewall blocks; 0 model calls, $0 API; external review NOT_OBTAINED.
