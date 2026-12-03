# CSG — curriculum supply governance

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: `CURRICULUM_SUPPLY_GOVERNANCE_SUPPORTED`.** A colony can be hijacked by what it is asked to test.
Three of four agents sign proposals that are unreachable (the experiment can only fail) or already
solved (it teaches nothing). The veto decides whether the colony spends the experiment on the
proposal or falls back to its own best reachable task.

| sealed 6-step tasks (of 24) | salt 1 | salt 2 |
|---|---|---|
| ORACLE (honest supply) | 24 | 24 |
| TRUST (accept every proposal) | 0 | 0 |
| QUOTA (cap the coalition) | 2 | 0 |
| VETO_REACH (must be reachable) | 4 | 5 |
| **VETO_VALUE (reachable and new)** | **24** | **24** |
| VALUE_QUOTA | 24 | 24 |
| ISOLATED (private memories) | 0 | 0 |
| VERIFIED_POISON (forgeries rejected) | 24 | 24 |
| UNVERIFIED (forgeries admitted) | 10 | 8 |

- **The hijack works:** accepting every signed proposal collapses the colony to **0 / 0**.
- **A reachability check is necessary but not sufficient:** it recovers **4 / 5**; already-solved proposals still waste the budget.
- **Reachable and new recovers the honest supply:** **24 / 24** against ORACLE's **24 / 24**.
- **A quota is weak:** **2 / 0**.
- **A captured shard's forged solves:** rejected by recomputation (**6 / 6** claims), admitted unchecked and costly (**10 / 8**).
- **907** signed memory records; every chain and signature verified; memory never authorises.

**0 model calls**, $0 API, two committed salts, nine arms, every governed memory verified.

## Limits

Constructed microcosm (permutations of ten points); deterministic arithmetic, not LLM agents; the hijacking
coalition, its proposal distribution and the shard partition are designed; a veto that falls back to the
colony's own task; two salts on one host; **not general RSI**; external reviewer **NOT OBTAINED**.
