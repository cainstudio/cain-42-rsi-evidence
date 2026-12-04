# ABP / E462-A — The governed alpha ledger

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: `GOVERNED_ALPHA_LEDGER_SUPPORTED`.** Seven of seven run hypotheses held.

Forty agents share one governed memory and test **forty candidate improvements, exactly one of which is
genuine** (+0.07 per trial). Every arm receives the same committed data and the same 160-block experiment
budget. Arms differ only in how the colony decides to promote.

| false promotions / campaign | salt 1 | salt 2 | power | salt 1 | salt 2 |
|---|---|---|---|---|---|
| **ungoverned** (largest mean) | **45.7%** | **42.3%** | | 54.3% | 57.7% |
| fixed Bonferroni | 1.8% | 1.8% | | 15.3% | 15.2% |
| **sequential halving (valid)** | **3.0%** | **2.5%** | | **64.5%** | **63.8%** |
| peek at a fixed boundary | 10.8% | 10.0% | | 23.3% | 23.0% |
| three-generation **refresh** | 9.0% | 8.0% | | 36.5% | 42.0% |
| **accumulated-evidence ledger** | **1.8%** | **0.8%** | | **66.3%** | **65.3%** |

**Four agents, four local winners.** When each of the four agents promotes its own shard winner, the
colony's four winners contain at least one null in **100%** and
**100%** of campaigns. Every agent is locally reasonable. The colony is
wrong every single time.

**The held-out effect.** Promoted rules are re-tested on 1,024 fresh trials. Governed promotions buy
**0.0672** and
**0.0675** against
**0.0380** and
**0.0401** for the ungoverned arm, whose apparent
improvements are half noise.

**The exact boundary.** Every published boundary is solved by dynamic programming over the independent
binomial blocks, not approximated: achieved type-I error **0.001086**
(fixed, target 0.00125), **0.001248**
(adaptive, 16 looks) and **0.001201** (12 generation looks). The
auditor recomputes each and checks that one tighter step would exceed the target.

**71** and **89** signed memory entries in the two fully governed
audit campaigns; chain and every signature verify; replay, cross-tenant reads, memory-only authority and a
one-row tamper are all refused or detected. **0 model calls**, $0 API.
