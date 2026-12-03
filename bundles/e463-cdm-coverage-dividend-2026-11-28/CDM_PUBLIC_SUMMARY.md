# CDM — The coverage dividend

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: `COVERAGE_DIVIDEND_SUPPORTED`.** Six of six run hypotheses held.

Four agents each have **60 pair-experiments** to spend over a **240-pair library** (16 permutations
of Z/64). Every experiment is a signed, hash-chained record in **one governed memory**. The sealed
set is **24 four-step tasks**; a task is solvable only if both of its pair behaviours are in the
library.

| same 240 experiments | distinct pairs | sealed solved (of 24) |
|---|---|---|
| **one shared memory** | **240.0 / 240.0** | **24.00 / 24.00** |
| four private memories | 152.2 / 152.8 | 9.46 / 9.54 |
| perfect static partition | 240 / 240 | 24.00 / 24.00 |
| shared memory + churn | 240 / 240 | 24.00 / 24.00 |
| private memory + churn | 152.0 / 152.5 | 9.46 / 9.79 |
| shared memory, ignored | 153.4 / 152.1 | 9.98 / 9.58 |
| forged records, trusted | 180 / 180 | 13.83 / 12.81 |
| forged records, verified | 240 / 240 | 24.00 / 24.00 |

**The dividend is exact.** The same 240 experiments buy **240 distinct pairs** through one memory
and only **~152** through four private memories. That is
**~63%** of the library for the same budget. The sealed
tasks show the cost: **24 / 24** shared vs **9.5 / 9.5**
private.

The memory also **matches a perfect static partition** without a planner, **survives churn** (two
agents replaced, new agents continue from the memory: **24 / 24** vs **9.5
/ 9.8**), and **rejects forged records** (trusting 60 forgeries leaves
**13.8 / 12.8**; recomputing them restores **24 / 24**).
The memory must be **read**: a shared store whose policy ignores it solves only
**10.0 / 9.6**.

**240** signed experiments per salt; the coverage **replays exactly** from the signed records
(240 pairs, 24 solved; 240
pairs, 24 solved); chain and every signature verify; tenant isolation,
replay refusal, tamper detection and no-authority probes pass; a four-process drill wrote one chain
with **4 distinct PIDs**; **0 model calls**, $0 API.
