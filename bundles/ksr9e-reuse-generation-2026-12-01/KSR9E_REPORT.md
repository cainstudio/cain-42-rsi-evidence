# KSR-9E: verified reuse creates a generation-2 search advantage

**Verdict:** `REUSE_GENERATION_ADVANTAGE_SUPPORTED` · 6/6 hypotheses

- G0 / G1 (no reuse): **0.062**
- RESTART: **0.062**
- **REUSE: 1.000**
- REUSE_HALF: **0.229** · REUSE_CORRUPT: **0.083** · FLAT: **0.417** · ORACLE: **1.000**

## What this is

A controlled demonstration in a constructed 64-point unary-function microcosm: six verified two-step macros learned at G1, then reused to compose four-step programs at G2. It shows the **mechanism** the KSR-8/KSR-9D diagnosis demanded — reuse changes candidate generation — under a matched 200-program budget. It is **not** general RSI, not a new discovery algorithm, and not evidence of open-world transfer.

## Controls

Restart-from-scratch cannot reach depth 4 and solves none; flat random search solves some by luck; a mismatched library does not help; a partial library gives partial advantage. The oracle bounds the microcosm.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**
