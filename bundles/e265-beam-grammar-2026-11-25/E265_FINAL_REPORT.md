# E265 — Final report: beam search over 3-term rules

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: NOT_SUPPORTED.** Beam search (width 6, ~3,960 evaluations) reached **0.9632** on the larger 3×3 held-out grammar, versus greedy **0.9569**, compute-matched random **0.8073**, table **0.8955**, random **0.3736**. It solved **5/24** sealed worlds exactly.

## Hypotheses
| Hypothesis | Verdict |
|---|---|
| H1_beam_gt_G0 | **SUPPORTED** |
| H2_beam_gt_greedy | **NOT_SUPPORTED** |
| H3_exact | **NOT_SUPPORTED** |
| H4_checkpoint_resume | **SUPPORTED** |
| H5_external_review | **BLOCKED** |

## What this means
Beam beats the table (H1) and the compute-matched random search, but the gain over greedy is not significant (H2) and the exact-solve rate remains **5/24** (H3). The larger grammar is not solved by beam search at this compute. This is the same ceiling E264 found, with a better mean but the same exact-solve failure.

## Limits
- constructed DNF; 16 dev + 24 sealed
- held-out structure inside the grammar
- external reviewer NOT OBTAINED
- same team; no third-party audit
