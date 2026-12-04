# E375 — The used-set law

**Verdict: USED_SET_LAW_SUPPORTED** · AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL

E372-T showed that reading the dependency row catches every transient. E375 asks what happens when an
action depends on **k** rows: the exact check costs k rows per use; a partial read of the used set is
sampling again; a rotation over the used set shortens the detection cycle.

| used set k | USED_ALL | 32-row sample of U | 32-row rotation of U | 32-row sample of the world |
|---|---|---|---|---|
| 2  | 100%, 0 wrong (2 rows) | 100%, 0 wrong | 100%, 0 wrong | 12.5% (w=1) |
| 8  | 100%, 0 wrong (8) | 100%, 0 wrong | 100%, 0 wrong | 12.5% |
| 32 | 100%, 0 wrong (32) | 100%, 0 wrong | 100%, 0 wrong | 12.5% |
| 64 | 100%, 0 wrong (64) | **50%** (w=1), ~1 wrong persistent | **0%** (w=1), 1 wrong persistent (caught in 1) | 12.5%, 6.18 wrong persistent |

**The law.** The exact boundary check reads all k rows of the used set U and catches every transient at
a cost of **k rows per use**. Reading 32 of a used set with k≤32 is the whole set; with k>32 it is a
sample with per-use probability **32/k**. A fixed rotation over U guarantees detection within
**ceil(k/32)** uses (1 for k≤32, 2 for k=64 — shorter than the 8-use world cycle), while a timed
adversary can still place a window between reads. **At the same 32-row cost, scoping to U beats
sampling the whole world for every k≤64** (100% vs 12.5% for k≤32; 50% vs 12.5% for k=64).

Development-only selection chose the full used-set check; the sealed set confirms it at 0 wrong uses
and cost k. 24 sealed instances · 8 development worlds · 0 model calls · $0 API · 0 weights. Engine
source withheld; the standalone verifier recomputes every cell, hypothesis and the verdict.
