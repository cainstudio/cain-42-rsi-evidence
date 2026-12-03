# E264 — Final report: larger held-out grammar

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: NOT_SUPPORTED.** Development used 2-literal-term, 2-term rules; sealed required **3-literal-term, 3-term rules** with negation. The full greedy grammar reached **0.9497**, restricted **0.8128**, table **0.8906**, random **0.4448**. It solved **5/24** sealed worlds exactly.

## Hypotheses
| Hypothesis | Verdict |
|---|---|
| H1_full_gt_restricted | **SUPPORTED** |
| H2_full_gt_table | **SUPPORTED** |
| H3_exact | **NOT_SUPPORTED** |
| H4_checkpoint_resume | **SUPPORTED** |
| H5_external_review | **BLOCKED** |

## What this means
The full grammar generalises **better** than the restricted grammar and the table on the larger held-out structure (H1/H2 supported), but it does **not** solve the 3×3 grammar exactly (H3 NOT_SUPPORTED, only 5/24). The greedy synthesizer finds useful terms but not always the full 3-term structure. This is a partial generalisation, published as such.

## Limits
- constructed DNF; 16 dev + 24 sealed
- held-out structure is inside the full grammar
- external reviewer NOT OBTAINED
- same team; no third-party audit
