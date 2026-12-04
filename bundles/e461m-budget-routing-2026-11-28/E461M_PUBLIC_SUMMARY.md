# E461-M — Budget-aware governed experiment routing

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: `BUDGET_AWARE_GOVERNED_ROUTING_SUPPORTED`.** Six of six run hypotheses held.

A colony runs **bounded** experiments whose costs differ. Every task family has a specialist at
**0.95 accuracy and 6 cost units**, and an efficient agent at **0.62 accuracy and 2 units**. Under a
fixed budget of **720 units**, the most accurate agent is the wrong choice: it wastes the budget.
The best use of the budget is the **success-per-cost** cell, and that cell is a different agent in
each family.

| solved under 720 units | salt 1 | salt 2 | cost / solve (1 / 2) |
|---|---|---|---|
| oracle (knows p and c) | 219.5 | 221.4 | 3.28 / 3.25 |
| **cost-aware screen** | **203.5** | **208.8** | **3.54 / 3.45** |
| static one-sample ratio | 187.1 | 191.6 | 3.85 / 3.75 |
| ratio UCB (uniform optimism) | 171.6 | 172.2 | 4.20 / 4.18 |
| **success-only UCB** | **109.5** | **109.3** | **6.57 / 6.59** |
| amnesiac screen (reset every 48) | 175.5 | 176.9 | 4.10 / 4.07 |
| random | 98.4 | 95.2 | 7.31 / 7.57 |

The cost-aware screen recovers **92.7%** and
**94.3%** of the oracle and beats the success-only policy by
**93.9** and **99.4** solved
tasks. The success-only policy solves only **49.9%** and
**49.4%** of the oracle and pays
**6.57 / 6.59** units per solve against the screen's
**3.54 / 3.45**.

Only the memory carries the policy: resetting it every 48 attempts drops the same screen to
**175.5 / 176.9**, and the screen **replays exactly** from the
signed attempt stream (215 = 215 and
216 = 216). No arm exceeds the budget in any
world; the screen spends **100.0% / 100.0%**
of it.

**413** and **408** signed attempts; chain and every
signature verify; tenant isolation, replay refusal, tamper detection and no-authority probes pass;
**0 model calls**, $0 API.

## Why this matters

A colony that learns "which agent is best" will spend its budget on the strongest, most expensive
agent and stop early. A colony that learns **which agent is best per unit of budget** keeps
experimenting. The governed memory is the ledger that makes the second policy possible — and the
evidence shows the difference is not small.
