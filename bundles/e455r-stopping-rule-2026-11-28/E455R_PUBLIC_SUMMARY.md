# E455-R — The Stopping Rule

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: `SEQUENTIAL_GOVERNED_RSI_SUPPORTED`.** Six of six gates held (H1–H4, H5b, H6); H5 is a
descriptive parity check.

Four agents share one signed, hash-chained governed memory and run a **stopping rule**: weak
candidates are dropped early and the budget is spent on the finalists. Every arm gets the same
**480 experiments of four sampled inputs**.

| arm | salt 1 | salt 2 |
|---|---|---|
| FIXED (4 experiments on every candidate) | **0.604** | **0.479** |
| RACE (sequential halving, one agent) | **0.917** | **0.938** |
| SHARED (four agents, one memory) | **0.917** | **0.854** |
| INDEPENDENT (four private shards) | **0.792** | **0.771** |
| UNVERIFIED (insider admitted unchecked) | **0.021** | **0.021** |
| VERIFIED (insider re-sampled) | **0.917** | **0.854** |

- The stopping rule beats uniform allocation by **+0.312**
  and **+0.458** at the same budget.
- One governed memory is **non-inferior** to four private shards
  (**+0.125** and
  **+0.083**).
- The insider's false statistic is adopted when unchecked (**0.021**) and
  rejected when a different agent re-samples 32 fresh rows (**0.917**).
- **Parity replication** (192 independent worlds): RACE **0.932**, SHARED
  **0.948**, difference **+0.016** — the 48-world gap was sampling noise.
- **1056** signed memory entries; every chain and signature verifies;
  cross-tenant read/write, replay, memory-authority and tamper probes all refuse. **0 model calls**, $0 API.

## Limits

Constructed 256-input selection microcosm; deterministic arithmetic, not LLM agents; the best
candidate is a designed near-miss; one host; two salts; external reviewer **NOT OBTAINED**.
