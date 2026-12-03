# OSCH — the organism scheduler

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: `ORGANISM_SCHEDULER_SUPPORTED`.** Six agents with different, family-specific proposal
accuracy share **one governed memory** and spend an equal budget of **192 experiments per mission**
on four exact-DNF families. The memory carries only signed, independently verified outcomes, and the
colony learns **its own experiment policy** from them.

| arm (campaign total, 576 attempts) | salt 1 | salt 2 |
|---|---|---|
| ORACLE (knows the competence matrix) | 282 | 281 |
| **COMMIT (the learned scheduler)** | **245** | **247** |
| BEST_GLOBAL (one best agent) | 110 | 115 |
| RELIABILITY (pure UCB1) | 170 | 135 |
| AMNESIAC (memory written, policy forgets) | 146 | 125 |
| TRUST_CLAIMS (trusts a signed claim) | 69 | 70 |
| AUDITED_CLAIMS (re-executes 25%) | 219 | 247 |
| ROUND_ROBIN | 104 | 103 |
| RANDOM | 106 | 112 |
| NO_MEMORY | 90 | 81 |

- The learned scheduler reaches **86.9%** and
  **87.9%** of the oracle's absolute solved count.
- Per-family routing beats **one best agent** by **135** and
  **132** solved tasks.
- The improvement is **carried by the memory**: yield rises **1.25×**
  and **1.63×** after mission 1, and the amnesiac policy falls to
  **49** / **35** solved in mission 3.
- A signed **claim** is not a verified outcome: trusting one collapses the campaign to
  **69** / **70**, *worse than no memory at all*, while a 25% re-execution
  audit restores **219** / **247**.
- Committing after calibration beats pure UCB1 by **75** and
  **112** solved tasks.

**0 model calls**, $0 API, two committed salts, 10 arms, every governed memory verified.

## Limits

Constructed exact-DNF microcosm; deterministic agents with a designed competence matrix, not LLM
agents; a declared weak insider, not an optimal adversary; a fixed 25% audit rate; two salts on one
host; **not general RSI**; external reviewer **NOT OBTAINED**.
