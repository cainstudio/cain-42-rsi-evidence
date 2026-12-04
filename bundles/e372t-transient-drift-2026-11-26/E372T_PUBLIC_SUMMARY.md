# E372-T — The transient drift

**Verdict: BOUNDARY_CHECK_DOMINATES** · AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL

E358/E364/E369 bound a drift that **persists**. E372-T lets the adversary change one shared dependency
row for a window of uses and revert it before the sweep reads it again.

| check (rows/use) | w = 1 | w = 5 | w = 30 | persistent |
|---|---|---|---|---|
| public sweep, timed by the adversary (32) | **0% caught, 1 wrong** | **0%, 5 wrong** | 100%, 7 wrong | 100%, 7 wrong |
| secret per-cycle sweep (32) | 11.6% | 60.3% | 94.5% | 94.5% |
| 32-row per-use lease (32) | 12.4% | 48.9% | 88.5% | 88.7% |
| **boundary check: read the dependency row (1)** | **100%, 0 wrong** | **100%, 0 wrong** | **100%, 0 wrong** | **100%, 0 wrong** |
| full 256-row check (256) | 100%, 0 wrong | 100%, 0 wrong | 100%, 0 wrong | 100%, 0 wrong |

**The law.** A sampling schedule has a per-step detection probability S/R, so a w-use transient is
caught with probability at most `min(1, wS/R)`; a per-cycle permutation samples **without replacement**
within a cycle (bracket `[1-(1-S/R)^w, min(1,wS/R)]`), a per-use i.i.d. lease samples **with
replacement** (exact `1-(1-S/R)^w`). An observable schedule is strictly worse: the adversary times the
window between reads and the transient is never seen (a persistent drift is the only case the period
bounds). Only a check that reads the dependency the action actually uses — **1 row per use** — catches
every transient, because a change can only affect an action whose input it changes.

Development-only selection chose the boundary check; the sealed set confirms it. 24 sealed instances ·
8 development worlds · 0 model calls · $0 API · 0 weights changed. Engine source withheld; the
standalone verifier recomputes every value, hypothesis and the verdict.
