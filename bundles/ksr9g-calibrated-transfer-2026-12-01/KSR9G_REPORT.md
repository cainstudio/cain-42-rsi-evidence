# KSR-9G: fresh-salt calibrated transfer

**Verdict:** `INCONCLUSIVE` · 3/5 supported, 1 inconclusive

- RESTART **0.000** · learned-only REUSE **0.096** · **CALIBRATE 0.717** · targeted oracle **1.000** · FLAT **0.733**
- Paired CALIBRATE − REUSE_A: **+0.6208**, sd 0.4852, **MDE80 0.0878**, n=240

## What this tests

KSR-9F showed the reuse advantage is content-specific. KSR-9G asks whether a **small in-domain calibration sample (12 tasks)**, from which the organism must recover the held-out macros by exhaustive pair matching, is enough to close that gap on 120 sealed held-out tasks. It is fresh-salt, row-level, and reports MDE before any claim. It is a constructed microcosm, not general transfer.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**
