# E255 — Final report: cross-environment CV on the graph grammar

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: NOT_SUPPORTED.** Five-fold cross-validated edge-triple selection was tested on the graph action grammar. It **lost to static max-MI** (0.6806 vs 0.6944), lost to exhaustive train-120 (0.7597), and did not significantly beat random (0.6708). Checkpoint/resume verified.

## Hypotheses
| Hypothesis | Verdict |
|---|---|
| H1_cv_gt_G0 | **NOT_SUPPORTED** |
| H2_gt_train | **NOT_SUPPORTED** |
| H3_gt_random | **NOT_SUPPORTED** |
| H4_checkpoint_resume | **SUPPORTED** |
| H5_external_review | **BLOCKED** |

## What this means
The DNF result did **not** transfer to the graph grammar. Cross-validation is not a general fix for experiment-selection heuristics; on this task max-MI is stronger and exhaustive train selection is stronger still. This is a clean cross-environment negative, and it narrows the claim: the E253 positive is task-specific.

## Resources
0 model calls, $0 API, wall 24.3 s. External reviewer **NOT OBTAINED**.

## Limits
- constructed graph task; 16 dev + 24 sealed worlds
- non-LLM; 0 API
- external reviewer NOT OBTAINED
- same team; no third-party audit
