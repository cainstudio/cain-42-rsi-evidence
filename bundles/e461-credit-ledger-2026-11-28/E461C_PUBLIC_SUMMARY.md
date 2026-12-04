# E461-C — Counterfactual credit: who actually raised the ceiling?

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: `COUNTERFACTUAL_CREDIT_SUPPORTED`.** Six of six run hypotheses held.

Four agents share **one governed memory**. Agent **draco** contributed duplicate copies of seven
behaviours already owned by **atlas** and **borealis**, plus two exclusive behaviours. Counting who
*appears* in a solution gives draco **14** of 24 tasks of credit. Leaving draco
out and re-solving gives it **2**: **12**
of that credit was presence, not contribution.

A fixed budget of **24 new admissions** is then split across the four agents, and **24 sealed
generation-1 tasks** measure the result:

| generation-1 solved (of 24) | salt 1 | salt 2 |
|---|---|---|
| oracle (upper bound) | 24 | 24 |
| **marginal credit** | **19** | **18** |
| uniform | 13 | 11 |
| presence credit | 12 | 13 |
| signed self-claim (trusted) | 0 | 0 |
| no allocation | 0 | 0 |

Marginal credit beats uniform by **6** and
**7** tasks and presence credit by
**7** and **5**, and it
recovers **79.2%** and
**75.0%** of the oracle.

**A signed claim is not credit.** The insider signs a claim of **21/24** for itself; recomputation
from the signed rows returns **{'atlas': 10, 'borealis': 7, 'cetus': 11, 'draco': 2}** and rejects the claim, and a
policy that trusts it solves **0** and **0** tasks.

**280** signed memory entries per salt; chain and every signature verify; a
duplicate admission is refused; a foreign tenant sees nothing; memory cannot authorize; a flipped
storage hash is detected; **4 distinct OS processes** appended to one chain; **0 model calls**, $0 API.

## Why this matters

A governed memory that credits *presence* rewards hoarding duplicates. One that credits the
**counterfactual** — what breaks when you leave the agent out — rewards the work that actually
carries the next generation. The colony can now tell the two apart, and it can reject a signed story
about who did what.
