# TCT — the team contract: a compatible pair, verified jointly

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: `TEAM_CONTRACT_SUPPORTED`.** A new six-term family can only be solved by **two agents
together**. The two strongest individuals on their halves — A6 on half A, A7 on half B — do **not**
compose. The compatible pair (A6, A8) is found only by probing the pair **jointly**.

| Phase 2 (of 1,000) | salt 1 | salt 2 | F4 s1 | F4 s2 |
|---|---|---|---|---|
| ORACLE (true pair matrix) | 895 | 885 | 190 | 155 |
| **TEAM (joint pair, two-stage)** | **870** | **864** | **190** | **155** |
| COLD (re-learns pairs from scratch) | 807 | 763 | 157 | 129 |
| MARGINAL (true halves, best A + best B) | 695 | 729 | 15 | 20 |
| CLOSED (best Phase-1 generalist alone) | 709 | 730 | 5 | 0 |
| TRUST (highest signed claims) | 685 | 709 | 5 | 0 |

- **Composition is not additive.** MARGINAL is given the **true** half competences (more information than TEAM)
  and still composes **A6+A7** (and
  **A6+A7**) — the strongest individual on each half — and solves
  **15 / 20** of 200 composite tasks, because that pair is incompatible.
- **TEAM admits the compatible pair** A6+A8 (51 of 60 probes)
  and A6+A8 (53 of 60), and solves **190 / 155**.
- **A signed claim is not a team.** TRUST admits **A10+A11** (claims 0.99/0.99) and solves
  **5 / 0**.
- TEAM reaches **97.2% / 97.6%** of the oracle and beats the strong cold
  re-learning control (807 / 763) by **+63 / +101**.
- **Probe cost:** 504 / 504 attempts (30 pairs × 12 + top 3 × 48), outside the task budget.
- **Governance:** every governed memory verifies; replay refused; tamper detected; **no authority from memory**.

**0 model calls**, $0 API, two committed salts, six arms.

## What this adds

The unit of admission is now a **contract**, not an agent. A pair is verified **as a pair**, because
the property that makes it work — compatibility — is invisible to any single-agent test. This closes
the failure OSR left open: a colony can now admit a capability that no member has alone.

## Limits

Constructed microcosm; a task outcome is a deterministic competence draw, so this measures
**admission and routing, not solver quality**; agents are deterministic with declared half
competences and a declared compatibility matrix, **not LLM agents**; the (A6,A7) incompatibility is
designed; TEAM's probe bill (504) is large and reported; two salts on one host; **not general RSI**;
external reviewer **NOT OBTAINED**.
