# CGO — the curriculum organism

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: `CURRICULUM_GOVERNED_RSI_SUPPORTED`.** Four agents each own only part of the curriculum and may attempt
only their own shard; the two-step prefixes of the three-step blocks live in *other* shards. One governed
memory plus a reachability-aware experiment policy reaches sealed cross-shard tasks that no single agent
can reach.

| sealed 6-step tasks (of 24) | salt 1 | salt 2 |
|---|---|---|
| ORACLE (upper bound) | 24 | 24 |
| **UNLOCK (curriculum, one memory)** | **24** | **24** |
| DEEPEST (reachable, longest first) | 24 | 24 |
| SHALLOWEST (reachable, shortest first) | 24 | 24 |
| RANDOM | 6 | 5 |
| UNREACHABLE (impossible first) | 0 | 0 |
| ISOLATED (private memories) | 0 | 0 |
| VERIFIED_POISON (claim rejected) | 24 | 24 |
| UNVERIFIED (claim admitted) | 22 | 23 |

- **Compounding:** the curriculum solves **5 → 16 → 24** and **3 → 19 → 24**
  sealed tasks across three generations, at a fixed budget.
- **The curriculum matters:** RANDOM reaches **6 / 5**;
  an impossible-first policy reaches **0 / 0**.
- **The memory matters:** isolated agents, each with only its own shard, reach
  **0 / 0**.
- **A signed claim is not evidence:** the verified arm rejects the false signed solve and keeps
  **24 / 24**; the unverified arm admits it and falls to
  **22 / 23**.
- **1879** signed memory records; every chain and signature verified; memory never authorises.

**0 model calls**, $0 API, two committed salts, nine arms, every governed memory verified.

## Limits

Constructed microcosm (permutations of ten points); deterministic arithmetic, not LLM agents; the shard
partition and the cross-shard sealed composition are designed; a fixed one-step unlock heuristic, not a
learned policy; two salts on one host; **not general RSI**; external reviewer **NOT OBTAINED**.
