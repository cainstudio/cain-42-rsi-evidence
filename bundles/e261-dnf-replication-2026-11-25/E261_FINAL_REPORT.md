# E261 — Final report: fresh-salt replication of E259

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: DNF_STRUCTURE_REPLICATED.** The 2-term DNF structure synthesizer was re-run on a **fresh salt, fresh development worlds and fresh sealed worlds**. It again solved **24/24 sealed worlds exactly** (mean **1.0000**). The 2-feature table reached **0.8042**; a random rule **0.4889**.

## Hypotheses
| Hypothesis | Verdict |
|---|---|
| H1_replicated_structure_gt_table | **SUPPORTED** |
| H3_gt_random | **SUPPORTED** |
| H2_exact | **SUPPORTED** |
| H4_checkpoint_resume | **SUPPORTED** |
| H5_external_review | **BLOCKED** |

## What this establishes
The E259 structure-learning result is **replicated on independent worlds**: structure synthesis recovers the hidden 2-term DNF where a 2-feature table cannot. Checkpoint/resume verifies. 0 API calls.

It remains a constructed DNF task with a fixed grammar; the hidden rule is inside the grammar. It is not general intelligence or RSI. External reviewer **NOT OBTAINED**.

## Limits
- constructed DNF; 16 dev + 24 sealed worlds
- 2-literal terms only; no negated literals beyond feature values
- external reviewer NOT OBTAINED
- same team; no third-party audit
