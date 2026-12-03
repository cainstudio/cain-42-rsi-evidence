# LEV-2 — can the improver improve itself?

**Verdict: `IMPROVER_NOT_IMPROVED`.** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · external review **NOT OBTAINED** · independent reproductions **0** · model calls **432** (Claude Opus 5.5) · **$1.03** · seals none yet.

## Question (frozen before the sealed run)

Does a Claude proposer beat local search at an equal meta-evaluation budget, and does Claude
**rewriting its own proposer instruction from its measured record** (P0 → P1 → P2) produce a
better improver? 24 lineages, two committed salts, 6 candidate configs per proposer, chosen
config run 6 generations on an unseen eval world (64 sealed tasks). AUC = mean solve rate.

## Result

| arm | sealed AUC | capacity (proposal yield) |
|---|---|---|
| R0 | 0.3542 | — |
| LS | 0.3541 | 0.3041 |
| RS | 0.3947 | 0.3034 |
| CL_P0 | 0.3905 | 0.3248 |
| CL_P1 | 0.3745 | 0.3314 |
| CL_P2 | 0.3843 | 0.3477 |

| tests | mean diff | wins / non-ties | p | 95% CI | Holm |
|---|---|---|---|---|---|
| H1 | +0.0365 | 17/22 | 0.00845 | [+0.0100, +0.0623] | fail |
| H5 | +0.0363 | 18/22 | 0.00217 | [+0.0112, +0.0612] | PASS |
| H2 | -0.0161 | 5/16 | 0.96159 | [-0.0407, +0.0095] | fail |
| H2c | +0.0066 | 13/24 | 0.41941 | [-0.0077, +0.0212] | fail |
| H3 | +0.0099 | 11/18 | 0.24034 | [-0.0034, +0.0237] | fail |
| H3c | +0.0163 | 15/24 | 0.15373 | [+0.0052, +0.0284] | fail |
| H4 | -0.0203 | 11/23 | 0.66118 | [-0.0524, +0.0100] | fail |

Holm order (step-down, family α = 0.05): H5 → H1 → H3c → H3 → H2c → H4 → H2.

## What it establishes

* **First order is real.** CL_P0 beats the frozen baseline R0 by **+0.0363** (p = 0.00217, Holm PASS). A frontier model raises the level of the process.
* **H1 is a genuine near-miss, not a null.** CL_P0 beats local search by **+0.0365** (raw p = 0.00845); the Holm threshold after H5 is 0.00833, so it misses by **0.00012**. Reported as a miss.
* **The improver did not improve.** CL_P1 is **worse** than CL_P0 product-wise (-0.0161) and capacity-wise (+0.0066, n.s.).
* **The rewritten proposer does not even beat random configs.** CL_P1 − RS = **-0.0203** (p = 0.66118).
* **Third order is not established.** CL_P2 recovers part of the loss (+0.0099 product; +0.0163 capacity, CI [+0.0052, +0.0284], p = 0.15373) but remains below CL_P0 and fails Holm.

## The honest reading

A frontier model is a **better proposer than local search at first order** (H5 passes; H1 is positive
but just misses Holm). Asking that same model to **rewrite its own instruction from a numeric record**
made it **worse**, and worse than random configuration sampling. This replicates CROWN-1/1b (clade
selection did not beat own-score) and CROWN-2 (a model proposer raised the level; the advantage did not
grow) with a stronger, fully preregistered design. The improver-improves-itself hypothesis fails on
this substrate. The result is a sealed negative, and it is informative: the missing ingredient is not
a stronger model, it is **headroom in the task, a generative representation space, and a promotion
signal that can see an improver** (see the OPEN-1 / GRAMMAR-2 / SELECT-3 plan).

## Reproduction

* rows: `LEV2_ROWS.json` (sha256 `818016a725036de5ca4c4a26f35b216d81d360b4985fd38af00187107fe37ca9`), 24 lineages from 4 shards
* preregistration: `LEV2_PREREGISTRATION.json` (sha256 `d4a0c45c43791536f909c9c8461b8a7abeb7228b9f52e4f4c46f230ac4b554ca`)
* analysis: paired one-sided sign test, ties dropped; Holm step-down; 10,000-resample bootstrap
  with the committed seed 20261130
* verifier: `python3 -I verify_lev2_offline.py <bundle>` re-derives every number from the rows

## Limits

Constructed permutation world with a planted motif hierarchy; the process space is **declared**
(5,400 configs), not open code; Claude proposes numeric configs from a record and never sees the eval
world or sealed tasks; one model family, outputs cached; the same team wrote world, engine and
analysis; no external reviewer. **Not general RSI, not AGI.**
