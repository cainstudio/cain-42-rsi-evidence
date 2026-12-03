# ALN — two-sided alignment under an adaptive probe

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: `NOT_SUPPORTED`.** Phase 2 relabels **both** the agents (`pi`) and the
meaning of the four displayed families (`sigma`). The colony probes adaptively and stops as soon as
the best **composed** alignment is separated from the runner-up. It worked on one salt and failed on
the other: **the split is the result.**

| Phase-2 total (of 576) | salt 1 | salt 2 |
|---|---|---|
| ORACLE (knows pi and sigma) | 298 | 309 |
| **ADAPT (adaptive probe, both sides)** | **269** | **216** |
| FIXED_AGENT (48 probes, pi only) | 235 | 229 |
| COLD (learns from scratch) | 233 | 240 |
| IDENTITY (Phase-1 map, no probe) | 203 | 172 |

- Salt 1: ADAPT **beats** a cold start by **36** and the agent-only probe by **34**.
- Salt 2: ADAPT **loses** to a cold start by **24** and to the agent-only probe by **13**.
- The composed alignment is recovered **exactly** in **3/3** and
  **1/3** missions.
- Probe cost: **[48, 32, 32]** and **[48, 48, 32]** attempts (of 528 across three missions).
- The honest bound (H5, reported): ADAPT reaches **90.3%** and **69.9%** of the oracle.
- Identity transfer is still harmful: **203** / **172** against a cold start (233 / 240).
- **Diagnosis (exploratory, not preregistered):** the two mis-identified salt-2 missions ended at the 3-round
  cap with a **margin of 0.0** — a tie between distinct compositions. Missions with the exact alignment solved
  **88.5** tasks on average; mis-identified missions solved **65.5** at **48.0**
  probes. **A tie is not a decision:** the guess cost more than the probes it saved, and the safe rule is to
  **abstain** at the cap and fall back to the probe evidence.

**0 model calls**, $0 API, two committed salts, five arms, every governed memory verified.

## Limits

Constructed microcosm with a designed competence matrix; deterministic agents, not LLM agents; both
the representation and the two mappings change, the competence structure does not; a fixed
log-likelihood margin and a 3-round cap; two salts on one host; **not general RSI**; external reviewer
**NOT OBTAINED**.
