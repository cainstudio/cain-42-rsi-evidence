# P-4 - paired selection (OMEGA seal pending)

**Verdict: PAIRED_SELECTION_SUPPORTED** . AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL . 0 model calls . external review NOT OBTAINED.

One change: the six candidate policies are scored on the same dev tasks with the same campaign seed
(common random numbers) instead of six different seeds. Budgets, tasks, targets and the frozen baseline
are identical. 54 paired cells (2 salts x 3 lineages x 3 sources x 3 targets).

| arm | within-type mean | cross-type mean | regressions (of 54) |
|---|---|---|---|
| CURRENT (per-candidate seeds) | **+0.0000** | +0.0278 | 13 |
| PAIRED (common seed) | **+0.2222** | +0.3056 | 12 |

38 of 54 cells changed. The seed artefact was most of P-3's negative
within-type mean; removing it raises within-type selection from 0.000 to +0.222 and cuts one regression.

## What this does not fix
12 of 54 cells still regress and the cross-type mean is positive but variable. Common random numbers
remove selection noise; they do not make a weak candidate space strong.

## Limits
Constructed DNF families; declared policy space; two salts, one host; no external reviewer;
0 independent reproductions.
