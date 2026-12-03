# E263 — Final report: held-out structure (negation) generalisation

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: HELD_OUT_STRUCTURE_SUPPORTED.** Development worlds used positive-literal DNF rules only; sealed worlds required **negated literals**. The **full grammar** solved **24/24 sealed worlds exactly** (mean **1.0000**). The restricted positive-only grammar reached **0.8181**, the 2-feature table **0.8142**, and random **0.5226**.

## Hypotheses
| Hypothesis | Verdict |
|---|---|
| H1_full_gt_restricted | **SUPPORTED** |
| H2_full_gt_table | **SUPPORTED** |
| H3_exact | **SUPPORTED** |
| H4_checkpoint_resume | **SUPPORTED** |
| H5_external_review | **BLOCKED** |

## What this establishes
A synthesizer with the **full grammar** generalises to a held-out structure family (negation) that development never exposed. A restricted grammar and a 2-feature table do not. Checkpoint/resume verifies. 0 API calls.

It is still a constructed DNF task with 2-literal terms and a fixed grammar; the sealed structure is inside the grammar. It is not general intelligence or RSI. External reviewer **NOT OBTAINED**.

## Limits
- constructed DNF; 16 dev + 24 sealed worlds
- 2-term rules of 2 literals; held-out structure is negation
- external reviewer NOT OBTAINED
- same team; no third-party audit
