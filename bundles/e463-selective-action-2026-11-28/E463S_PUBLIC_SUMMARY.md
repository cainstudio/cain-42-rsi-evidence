# E463-S — Selective governed action: act on a bound, not on a belief

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: `SELECTIVE_GOVERNED_ACTION_SUPPORTED`.** Six of six run hypotheses held.

Many agents share **one governed memory**. Per task family the colony decides whether to act at all:
acting pays **1.0** on success and **-1.5** on failure in the hard family; abstaining pays a safe
**0.55**. The colony acts only when a **one-sided 90% Wilson lower bound** on the designated agent's
success clears the fallback.

| reward per 500-task world | salt 1 | salt 2 |
|---|---|---|
| oracle (knows the truth) | 291.1 | 291.0 |
| **calibrated bound** | **273.6** | **273.6** |
| point estimate (mean) | 272.7 | 270.0 |
| always act | 182.0 | 181.8 |
| over-cautious (bound 0.75) | 251.2 | 251.8 |
| UCB routing, always act | 138.2 | 143.2 |
| never act | 220.0 | 220.0 |

**Catastrophic actions per world:** calibrated **0.42** /
**0.20**, point estimate **4.20** /
**5.50**, always act **58.58** /
**58.83**.

**The result is tail insurance, not a mean lift.** The bound costs **0.9**
and **3.6** reward units — inside the pre-registered 4-unit parity
band — while the worst world improves by **34.3** and
**24.4**. It cuts catastrophic actions by
**10×** and
**28×** and beats
always-acting by **91.6** and **91.8**.

**1121** signed memory entries per salt; chain and every signature
verify; a duplicate write is refused; a foreign tenant sees nothing; memory cannot authorize; tampering
is detected; **4 distinct OS processes** appended to one chain; **0 model calls**, $0 API.

## Why this matters

An agent that acts on its best guess takes the occasional catastrophe. An agent that acts only on a
**bound** pays almost nothing in expectation and removes the tail. That is the operational meaning of
*no verified authority, no execution* — and the memory is what makes the bound auditable.
