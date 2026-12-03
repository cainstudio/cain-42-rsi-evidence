# EXS — the experiment set is part of the claim

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: `EXPERIMENT_SET_COMMITMENT_SUPPORTED`.** Twelve 64-row designs, a 240-label budget, and a colony that must
publish one design and claim it improves. Null / global / local worlds, two salts, 200 campaigns each.

| arm | null (s1 / s2) | global (s1 / s2) | local (s1 / s2) |
|---|---|---|---|
| scan, test the winner on the scan rows | **5.0% / 2.5%** | 35.5% / 38.0% | 96.0% / 94.0% |
| **confirm on the winner's unread rows** | **0.0% / 0.0%** | 0.0% / 0.0% | **98.5% / 99.0%** |
| "confirm" on copies of the scan rows | **58.5% / 64.0%** | 98.0% / 98.5% | 99.0% / 99.5% |
| **committed set, pooled** | 0.5% / 0.0% | **77.5% / 77.0%** | 10.0% / 11.5% |
| committed set, corrected pick | 0.0% / 0.0% | 0.0% / 2.0% | 70.0% / 72.0% |
| oracle | 0.0% / 0.0% | 100% / 100% | 100% / 100% |

- **A fake confirmation is the most dangerous arm in the study:** copying the scan rows and calling them fresh
  declares on **58.5% / 64.0%** of null worlds while looking like the best arm everywhere else.
- **A real fresh confirmation is exact:** **0.0%** on null, **98.5% / 99.0%** on a local effect, and blind to a global one.
- **Pooling a committed set is the global instrument:** **77.5% / 77.0%** against **0.0%** for confirming one winner.

**0 model calls**, $0 API, two committed salts, six arms, 3,600 campaigns.

## The law

**The experiment set is part of the claim.** A test chosen after the data is a claim, not evidence; a
confirmation drawn from the rows that chose the winner is not a confirmation. Fresh rows fix selection
exactly and are blind to a weak global effect; a committed pool is the global instrument and is blind to a
local one. The governed memory's job is to record **which rows chose** and **which rows confirmed**, so a
third party can check the difference.

## Limits

Constructed microcosm; fresh world per campaign; four deterministic policies, **not LLM agents**; fixed
effect sizes; Bonferroni corrections only; two salts on one host; **not general RSI**; external reviewer
**NOT OBTAINED**.
