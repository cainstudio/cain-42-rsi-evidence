# LEX-1 — Does an improved discovery process find better discovery processes?

Verdict: `NOT_SUPPORTED`. Level E gate: **NOT_SUPPORTED**. Public Level E: **NOT ESTABLISHED**.

| arm | sealed yield (salt 1) | (salt 2) |
|---|---|---|
| A0 original process | 0.269444 | 0.294792 |
| A1 improved process | 0.235243 | 0.316319 |
| A2 = A1 searching processes | 0.301563 | 0.323611 |
| A3 = A2 searching processes | 0.314236 | 0.292014 |
| C2 = A0 on the same evidence | 0.327257 | 0.322049 |
| CM compute-matched A0 | 0.272569 | 0.276563 |
| random process (mean) | 0.284418 | 0.250787 |
| oracle ceiling (never used) | 0.697917 | 0.697917 |

**Level E gate: A2 − C2 = -0.012066 (p = 0.6782, MDE80 = 0.065362).**

The improved process beats a *random* process (+0.044984, p = 0.0232) but is **not** better than the
*original process applied to the same fresh evidence at the same budget*. Compounding fails (A3 − A2 = -0.009462).

## What this establishes

1. An in-sample process improvement is real but does not transfer to a better meta-search.
2. The bottleneck is **evidence fidelity and generalization** of the process-selection step, not the
   size of the process space or the recursion depth.
3. The Level-E negative is decision-grade (observed −0.012 against MDE 0.065).

## Limits

Constructed microcosm; operator-declared spaces; deterministic, 0 model calls; record-level
verification (engine source withheld); two salts, one host; no external reviewer.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED.**
