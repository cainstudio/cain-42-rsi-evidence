# XFR — transfer the abstraction, not the identity

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: `ABSTRACTION_TRANSFER_PARTIAL`.** Six agents share one governed memory. Phase 1 teaches the
colony which agent is strong on which family. Phase 2 changes the world: the targets become symbol
sequences and **the four specialist roles are relabelled every mission**. The arms differ only in what
they transfer.

| Phase-2 total (of 288) | salt 1 | salt 2 |
|---|---|---|
| ORACLE (knows the new map) | 312 | 301 |
| COLD (learns from scratch) | 241 | 230 |
| **TYPE (re-identifies, reuses the role map)** | **239** | **233** |
| WRONG_ROLE (carries the Phase-1 identity map) | 181 | 137 |
| FLAT (carries the per-agent counts) | 147 | 100 |

- **Identity transfer is harmful.** FLAT and WRONG_ROLE both lose to a cold start on both salts
  (147 / 100 and 181 / 137 versus
  241 / 230).
- **Re-identification beats the identity map** by **58** and
  **96** tasks at the same budget.
- The 48-probe calibration recovers **12/12** and
  **12/12** specialist roles.
- **The honest bound (H5, reported):** transfer is **not** reliably better than a cold start. It wins on salt 1
  (**239** vs 241) and loses on salt 2 (**233** vs 230), because a cold
  colony can explore the new world itself and the probe budget is not always repaid.

**0 model calls**, $0 API, two committed salts, five arms, every governed memory verified.

## Limits

Constructed microcosm with a designed competence matrix; deterministic agents, not LLM agents; the
representation and the agent-to-role assignment change, the competence structure does not; 48 probes;
two salts on one host; **not general RSI**; external reviewer **NOT OBTAINED**.
