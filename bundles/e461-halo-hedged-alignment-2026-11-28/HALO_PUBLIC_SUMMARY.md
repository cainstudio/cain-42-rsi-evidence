# HALO — hedged alignment

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: `HEDGED_ALIGNMENT_SUPPORTED`.** Six missions per salt, 96 experiments each, and the four
specialist agents are permuted across the four task families every mission. A one-round probe (16
experiments) usually narrows the alignment but does not settle it. The question is what to do with the
**surviving set**: commit to the single most likely alignment, refuse and round-robin, or **hedge**.

| Phase-2 solves (of 576 per salt) | salt 1 | salt 2 |
|---|---|---|
| ORACLE (knows the alignment) | 287 | 302 |
| **HEDGE_GREEDY (posterior-predictive)** | **265** | **273** |
| HEDGE (posterior sampling) | 275 | 273 |
| COMMIT1 (one probe, then the MAP alignment) | 256 | 247 |
| COMMIT3 (three probe rounds, then MAP) | 203 | 168 |
| ABSTAIN1 (refuse on a tie, round-robin) | 211 | 130 |
| COLD (learn from scratch, no abstraction) | 117 | 113 |
| IDENTITY (the Phase-1 map, no probe) | 140 | 104 |

- **Hedge vs commit:** **+9** and **+26** tasks over the
  fixed-probe commit, and **92.3% / 90.4%** of the oracle.
- **Where it matters:** on the **9 ambiguous missions** (probe posterior odds < 1.2)
  the hedge solves **387** against **360** for the commit.
- **No tax where the probe is clear:** on the remaining missions the difference is
  **2.6667** tasks on average.
- **Not a coin flip:** hedging beats refusing (**211 / 130**) and a cold
  start (**117 / 113**) on both salts.
- **Thresholds:** all three commit-threshold variants beat the one-probe commit on both salts.
- **The rule:** **choose the agent with the best posterior-predictive success rate, not the agent of the
  single most likely alignment.** The posterior-predictive choice minimises expected loss for the family;
  choosing one alignment's agent does not. A signed record proves authorship, not competence.

**0 model calls**, $0 API, two committed salts, eleven arms, every governed memory verified.
**Not general RSI.** Constructed microcosm with a designed competence matrix; deterministic agents, not LLM
agents; external reviewer **NOT OBTAINED**.

## Limits

- Constructed microcosm: tasks are length-f symbol sequences; success is a Bernoulli draw from a declared competence matrix.
- Deterministic agents with a designed matrix (0.55 / 0.07 / 0.09), not LLM agents; 0 model calls.
- The Phase-1 world is the identity assignment; Phase 2 permutes the four specialists across the families per mission.
- The probe is one attempt per specialist-family cell per round; the ambiguity threshold is 1.2 nats of posterior odds.
- The Phase-1 prior is tempered with 8 pseudo-observations per cell; other strengths are not tested.
- Two salts on one host; the examiner is a program, not an independent human reviewer.
- Not general RSI; external reviewer NOT OBTAINED; no third-party audit.
