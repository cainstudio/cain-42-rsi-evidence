# E369 — The cost frontier under a timing adversary

**Verdict: FLAT_BUDGET_TIMING_LAW_SUPPORTED** · AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL

E364 showed a fixed sweep cycle bounds a timing adversary at **K = ceil(|R|/B)**. E369 asks whether an
**adaptive budget** — more rows after an alarm, fewer while quiet — can beat a flat budget at the same
long-run cost.

| schedule (equal long-run cost) | timing bound | mean latency | rows/round |
|---|---|---|---|
| **FLAT** (B rows, period K) | **8** | 4.28 | 31.22 |
| BURST (same period, 0/2B rounds) | **8** | 4.27 | 31.22 |
| ADAPT (2 fast : 1 slow, duty-matched) | **16** | 5.52 | 31.22 |
| RANDOM period fast/slow | **16** | 5.69 | 33.66 |
| FULL 256/round | 1 | 1.00 | 250 |

**The law.** A time-invariant schedule with period K covering every row once per period has a bound of
**exactly K**, no matter how the K rounds are distributed. When the budget varies over time, the bound
is set by the **slowest** period (and the transition across a period boundary), not by the average. At
an equal long-run cost, the flat schedule minimises the worst case: **spending the budget evenly is the
only lever.** The two-level policy's bound is 2.0× the flat bound at the same cost.

Development-only selection chose FLAT; the sealed set confirms it. 24 sealed instances · 8 development
worlds · 0 model calls · $0 API · 0 weights changed. Engine source withheld; the standalone verifier
recomputes every gap, bound, hypothesis and the verdict from the published rows.
