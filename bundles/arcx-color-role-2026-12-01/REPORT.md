# ARCX-1 — color-role canonicalisation on the real ARC-AGI-1 evaluation set

**Verdict: `COLOR_ROLE_NOT_SUPPORTED`.** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL.

## Question

The prior gates (global bbox crop, periodic tile, largest object, dihedral orientation) did not beat the raw DSL
on dev. Color-role canonicalisation was the one positive dev signal (0.550 vs 0.520 on 100 training tasks). Does it
hold on the **400 sealed ARC-AGI-1 evaluation tasks**?

## Design

- 400 official evaluation tasks; train pairs are the only selection data; evaluation outputs are never used.
- 3 arms: RAW, COLOR (first-appearance color permutation, inverted on the prediction), SHUFFLE (a deterministic
  random permutation per task, same construction) — the control that separates canonicalisation from any permutation.
- Declared DSL, depth 2, 450 programs per task. Deterministic; 0 model calls.
- SESOI 0.03 cell accuracy; paired per task; MDE 0.0157, so the design is decision-grade for 3 points.

## Result

| arm | mean cell accuracy |
|---|---|
| RAW | 0.5329 |
| COLOR | 0.5438 |
| SHUFFLE | 0.5327 |

| contrast | mean | 95% CI | MDE | p | outcome |
|---|---|---|---|---|---|
| COLOR − RAW (cell) | +0.0109 | [-0.0001, +0.0219] | 0.0157 | 0.026 | INFORMATIVE_NULL |
| COLOR − SHUFFLE (cell) | +0.0111 | [-0.0008, +0.0229] | 0.0169 | 0.033 | INFORMATIVE_NULL |
| COLOR − RAW (exact) | +0.0000 | [+0.0000, +0.0000] | 0.0000 | 1.000 | INFORMATIVE_NULL |

**Not supported.** Color canonicalisation moves cell accuracy by +1.1 points, below the 3-point bar, and the
permutation control moves by the same scale. Exact solve rate does not move. This is a properly powered
**negative** on a real benchmark: the representation does not help.

## Limits

- The DSL is a declared 35-primitive depth-2 library; a stronger solver could change the base rate, not necessarily the contrast.
- COLOR was selected after a 100-task **dev** gate (raw 0.5202, color 0.5500); the evaluation set was untouched.
- Cell accuracy is a graded endpoint; the official ARC metric is exact solve, which is reported and unchanged.
- Deterministic engine, 0 model calls; one host; no external reviewer, no independent reproduction.
