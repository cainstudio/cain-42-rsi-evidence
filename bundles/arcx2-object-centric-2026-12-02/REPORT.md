# ARCX-2 — object-centric representation on the real ARC-AGI-1 evaluation set

**Verdict: `OBJECT_CENTRIC_NOT_SUPPORTED`.** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL.

## Question

ARCX-1 showed colour canonicalisation does not help. ARCX-2 tests the untested half of the master prompt's
N+1 cycle: does **object-centric decomposition** (select/crop/mask an object; complete the grid by its own
symmetry) beat the raw depth-2 DSL on the sealed ARC-AGI-1 evaluation set, **beyond a random-object control**?

## Design

- 400 official evaluation tasks; train pairs are the only selection data; evaluation outputs never used.
- Arms: RAW (declared 35-primitive depth-2 DSL), OBJ (RAW + 10 object primitives), RANDOM (the same object
  primitives with a deterministic arbitrary object choice — the representation-specific control).
- Budget 450 programs per task for every arm. Deterministic; 0 model calls.
- SESOI 0.03 cell accuracy; paired per task; MDE 0.0279 (decision-grade at 0.03).

## Result

| arm | mean cell accuracy |
|---|---|
| RAW | 0.5329 |
| OBJ | 0.5447 |
| RANDOM | 0.5251 |

| contrast | mean | 95% CI | MDE | p | outcome |
|---|---|---|---|---|---|
| OBJ − RAW (cell) | +0.0118 | [-0.0077, +0.0313] | 0.0279 | 0.118 | SIGNIFICANT_BELOW_SESOI |
| OBJ − RANDOM (cell) | +0.0196 | [+0.0022, +0.0370] | 0.0249 | 0.014 | SIGNIFICANT_BELOW_SESOI |
| OBJ − RAW (exact) | +0.0100 | [+0.0002, +0.0198] | 0.0140 | 0.022 | INFORMATIVE_NULL |

**SIGNIFICANT_BELOW_SESOI.** The representation-specific control decides the claim: a gain that the random-object
control matches is coverage, not representation.

## Limits

- Real benchmark, but a **declared** depth-2 DSL; this is not an ARC-AGI leaderboard claim.
- Cell accuracy is graded; the official exact-solve metric is reported (+0.0100).
- One host, 0 model calls, record-level verification (engine withheld); no external reviewer.
