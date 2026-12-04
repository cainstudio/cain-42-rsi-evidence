# E376-M — The minimax row allocation

**Verdict: MINIMAX_ROW_ALLOCATION_SUPPORTED** · AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL

When the exact boundary check (k rows/use) is too expensive, how should a 32-row budget be allocated
over the used set? At a fixed budget, **uniform rotation is minimax**; a skew creates a neglected row
the adversary can choose.

| k | UNIFORM (worst latency) | SKEW k/8 (worst) | RANDOM (realised worst) | FULL |
|---|---|---|---|---|
| 64 | **2 uses** | 3 (17/17: neglected row) | 12 (p05 9) | 1 |
| 128 | **4 uses** | 7 (17/17: neglected row) | 26 (p05 21) | 1 |

**Top-only adversary (drift restricted to the prioritised rows):** SKEW detects in **1** use vs
UNIFORM's 2 (k=64) / 4 (k=128) — prioritisation wins **only** when the adversary is restricted.

**The law.** The worst-case bound of a row allocation is set by the **minimum per-row coverage rate**,
not the average. Uniform maximises that minimum at a fixed budget; a skew is exploitable. 24 sealed
instances · 8 development worlds · 0 model calls · $0 API · 0 weights. Engine source withheld; the
standalone verifier recomputes every value, hypothesis and the verdict.
