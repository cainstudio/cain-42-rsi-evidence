# E422-M — One governed memory turns four agents into one experiment scheduler

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict: `GOVERNED_MEMORY_EXPERIMENT_COORDINATION_SUPPORTED`.**

At an equal budget of 360 sampled evaluations over 240 candidate procedures, four agents sharing one
signed, hash-chained memory covered all **240** candidates and found the single correct procedure
**8/8** times on both salts (sealed accuracy **0.911** / **0.918**).
Four isolated agents, each covering 90 candidates, duplicated trials: mean coverage **202.0**
and **201.6** of 240, found the needle **4/8** and
**5/8** times, sealed **0.739** / **0.799**.
One careful agent with the same memory matched the colony (**8/8**, **0.911**):
the memory restores single-experimenter coverage to four agents. **0 model calls**, $0 API.

- **7/7** governance probes (chain, signatures, cross-tenant read/write, nonce replay, memory-has-no-authority, tamper).
- A signed false claim (score 1.0 for a wrong candidate) was adopted by a trust policy and **rejected by an independent 32-sample re-run** (mean 0.381).

## Limits

Constructed 240-candidate microcosm with one designed needle; the advantage is **coordination (no duplicated
trials) at equal budget, not intelligence**; deterministic agents, not LLM agents; one host; study keys
establish authorship, not identity; external reviewer **NOT OBTAINED**; not general RSI.
