# E252 — Winner's-curse-corrected recursive improvement

**CAIN-42 is an AGI–RSI research organism.** · **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict (preregistered rule): `PARTIAL`**

## Why this study
Across E145, E162–E165, E248 (H01, H06) and E251 the organism's self-improvement lineages promoted candidates that
looked better on development data and were not better on sealed data. E252 asks whether the acceptance rule is the
cause: the same proposer (16 mutations of a 5-gene research policy per generation) runs under two compute-matched rules —
**NAIVE** (pick the best of 16 on 48 dev tasks, promote if it beats the parent on the same tasks) and **SPLIT** (pick the
best on 40 selection tasks, then confirm against the parent on 88 independent tasks with a paired one-sided t-test,
p < 0.05). Both spend 816 task-evaluations per generation. 8 lineages × 6 generations × 2 salts; every champion of every
generation scored on 400 sealed tasks per salt (common random numbers); flat random search with the same lineage budget.

Preregistration `3f7b585ed04658c2…` frozen 2026-11-25T11:14:25Z (commit after `98ba999d9`),
before any sealed task existed; sealed salts committed by SHA-256 and revealed after the run.

## Sealed results (main salt, 400 tasks)
| arm | sealed mean |
|---|---|
| G0 | 0.7246 |
| NAIVE | 0.8083 |
| SPLIT | 0.7893 |
| RANDSEARCH | 0.7903 |

Per generation (lineage average): SPLIT 0.7246 → 0.7496 → 0.7657 → 0.7828 → 0.7876 → 0.7876 → 0.7893; NAIVE 0.7246 → 0.7690 → 0.7831 → 0.7976 → 0.8014 → 0.8056 → 0.8083.

## Replication salt (fresh dev streams, 400 new sealed tasks)
| arm | sealed mean |
|---|---|
| G0 | 0.7315 |
| NAIVE | 0.8289 |
| SPLIT | 0.8088 |
| RANDSEARCH | 0.8051 |

## Hypotheses
- **H1_split_gt_G0: SUPPORTED** · mean diff +0.0647 (95% CI +0.0400..+0.0894), one-sided p 2.23e-07, Holm p 6.7e-07, 7/8 lineages positive
- **H3_split_gt_naive: NOT_SUPPORTED** · mean diff -0.0190 (95% CI -0.0289..-0.0091), one-sided p 1, Holm p 1, 2/8 lineages positive
- **H6_split_gt_randsearch: NOT_SUPPORTED** · mean diff -0.0010 (95% CI -0.0118..+0.0098), one-sided p 0.57, Holm p 1, 5/8 lineages positive
- **H2_fewer_false_promotions: SUPPORTED** · SPLIT 2/20 false promotions, NAIVE 29/93, Fisher one-sided p 0.0428
- **H4_compounding: SUPPORTED** · significant improving steps 4/6, significant declining steps 0
- **H5_replication: SUPPORTED** · mean diff +0.0773 (95% CI +0.0506..+0.1041), one-sided p 1.41e-08, 8/8 lineages positive
- **exploratory_replication_split_gt_naive: EXPLORATORY** · mean diff -0.0201 (95% CI -0.0301..-0.0101), one-sided p 1, 1/8 lineages positive
- **exploratory_replication_split_gt_randsearch: EXPLORATORY** · mean diff +0.0037 (95% CI -0.0080..+0.0154), one-sided p 0.266, 4/8 lineages positive

A *false promotion* is an accepted successor whose sealed mean is not above its parent's.

## Evidence
- Same-code re-execution of every champion on the revealed salts reproduced every run aggregate: **True**.
- 32 hash-chained lineages, 192 generation checkpoints; the offline verifier recomputes every acceptance decision from the recorded dev scores and every hypothesis from the sealed rows.
- 0 model calls, $0.00 API spend, wall clock 1196.6 s on one host (6 workers).
- External reviewer: **NOT OBTAINED** (gate BLOCKED).

## What this does and does not show
- constructed rule-identification domain written by the same team
- the proposer mutates a human-designed 5-gene configuration; it writes no code
- sample-splitting against the winner's curse is a known statistical remedy; E252 tests whether it works inside this organism's loop, not a new statistical method
- one host; same team wrote engine, tasks and verifier; no external reviewer
- engine source withheld (IP rule); public verification is record-level
- A code-path smoke test (2 lineages × 2 generations × 20 tasks, throwaway salts) ran before the freeze; it used no sealed salt.

AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL. Team: Vincent Noriega (founder) and his two co-founders.
