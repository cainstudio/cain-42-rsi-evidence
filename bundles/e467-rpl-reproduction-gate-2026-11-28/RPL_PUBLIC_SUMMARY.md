# RPL — the reproduction gate: a result is not evidence until someone else can re-run it

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: `NOT_SUPPORTED`.** 64 candidates over 256 rows; each is evaluated on 64 rows chosen by a
hidden tie-break. Half the agents record it. A promotion must reproduce the **exact claimed score**.

| arm | false (nulls) s1 | s2 | true kept s1 | s2 | unreproduced promotions |
|---|---|---|---|---|---|
| ORACLE (true p) | 0.0 | 0.0 | 1.0 | 1.0 | 0 |
| **COMPLETE (full record)** | **0.03125** | **0.03125** | **0.625** | **0.6875** | **0** |
| TRUST (no reproduction) | 0.03125 | 0.03125 | 0.625 | 0.6875 | 3 |
| REPEAT (same agent) | 0.03125 | 0.03125 | 0.625 | 0.6875 | 3 |
| RECIPE (independent re-run) | 0.03125 | 0.03125 | 0.53125 | 0.53125 | 0 |
| AUDIT (refuse incomplete) | 0.0 | 0.0 | 0.40625 | 0.34375 | 0 |

- **Self-repetition promotes exactly what trust promotes** (21 = 21, 23 = 23): reusing private state is not reproduction.
- **An independent re-execution rejects 14.3% / 21.7% of promotions**, and every rejection is a score that did not reproduce.
- **A complete record costs nothing**: 0.625 / 0.6875 retention with **0** unreproduced promotions.
- **Refusing an incomplete record costs power**: AUDIT keeps 0.40625 / 0.34375 — the price of a record that cannot be re-run.
- **Governance:** chain and signatures verify; recipes are written before results; replay refused; an edited recipe is detected; **no authority from memory**.

**0 model calls**, $0 API, two committed salts.

## The law

**Self-repetition is not reproduction.** A different agent executing the record is the only test that catches a
parameter the record never contained. Completeness at creation is free; refusing an incomplete record after the
fact is not.
