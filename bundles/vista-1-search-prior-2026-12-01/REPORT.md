# VISTA-1 — a learned search prior vs compute-matched cold search

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL.

**Verdict: `SEARCH_PRIOR_TRANSFER_NOT_SUPPORTED` (2/6).**

12 features; a target is a 3-literal conjunction (2024 candidates); each generation draws a fresh target
from a structured family. Arms get 4 x 120 candidate evaluations. The learned prior is updated from the
literals of the rules it discovers and carried across generations.

## Final held-out accuracy (mean over 24 lineages)

| arm | salt 1 | salt 2 |
|---|---|---|
| COLD | 0.8812 | 0.8888 |
| COLD_BIG | 0.9215 | 0.9194 |
| PRIOR | 0.8480 | 0.8633 |
| PRIOR_RESET | 0.8734 | 0.8647 |
| ORACLE | 0.8841 | 0.8690 |

## Finding

The learned prior **lost**: PRIOR−COLD = −0.033 (salt 1, NEGATIVE) and −0.026 (salt 2). Worst of all,
**concentrating all 480 evaluations on the final target (COLD_BIG) beat everything** (0.922 / 0.919),
including the oracle prior. The prior overfits the majority feature set and misses minority literals;
uniform search with more budget on the decisive target is stronger. Another replicated negative on
process learning, on a new substrate and with a new control.

## Limits

- constructed 3-literal conjunction microcosm over 12 features; 2024 candidates
- the hot-feature family is designed; the agent is not told which features are hot
- a target is solved exactly when the discovered rule equals it; held-out accuracy is the graded endpoint
- the prior is a declared feature/sign distribution, not free code
- two salts, 24 lineages, one host; no external reviewer; no independent reproduction
- this is a PROCESS-LEARNING result, not Level E: it does not show improvement of the improver
- AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL.
