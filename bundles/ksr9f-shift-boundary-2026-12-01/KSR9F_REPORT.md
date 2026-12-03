# KSR-9F: the reuse advantage is content-specific, not generic

**Verdict:** `SHIFT_BOUNDARY_CONFIRMED` · 6/6 hypotheses

- In-distribution: REUSE_A **1.000** vs RESTART **0.000**, FLAT **0.604**
- Distribution shift (held-out macros): REUSE_A **0.021** vs RESTART **0.000**, FLAT **0.562**
- Targeted library (positive control): TARGET_B **1.000**; FULL **1.000**; ORACLE **1.000**

## What this means

The KSR-9E advantage is **not** a generic "reuse is better" effect. When the sealed targets use macros the library never learned, the learned library gives no advantage; a library containing the right macros restores it. The mechanism is **content-specific verified reuse**, and open-world transfer remains unsolved. This is a published negative boundary, not an RSI claim.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**
