# E259 — Final report: 2-term DNF structure synthesis

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: DNF_STRUCTURE_SUPPORTED.** A 2-term DNF structure synthesizer selected on an independent validation split solved **24/24 sealed worlds exactly** (mean **1.0000**). The 2-feature table (G0) reached **0.8024**, the train-selected rule **1.0000**, and a random rule **0.4569**.

## Hypotheses
| Hypothesis | Verdict |
|---|---|
| H1_structure_gt_table | **SUPPORTED** |
| H2_val_noninferior_train | **SUPPORTED** |
| H3_gt_random | **SUPPORTED** |
| H4_checkpoint_resume | **SUPPORTED** |
| H5_external_review | **BLOCKED** |

## What is real
This is the first fully supported capability result in the E239–E259 line. **Structure** — a 2-term DNF with 2-literal conjunctions — recovers the hidden rule that a 2-feature table cannot represent. Validation selection is non-inferior to train selection. Checkpoints and resume verify. 0 API calls.

It is still a constructed DNF task with a small, fixed grammar. It is not general intelligence, not RSI, and not evidence that the organism can discover arbitrary structure. The external reviewer is **NOT OBTAINED**.

## Limits
- constructed DNF; 16 dev + 24 sealed worlds
- 2-literal terms only; no negated literals beyond feature values
- external reviewer NOT OBTAINED
- same team; no third-party audit
