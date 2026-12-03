# CAIN-42 Evolution 270 — Quotient/Preimage-Abstraction AST8 RSI Report (14 Arms × 9 Domains)

**Legal Entity:** FIRME AI CORPORATION · **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**  
**Hypothesis H01 Verdict:** **`SUPPORTED`**

## 1. 14-Arm Equal-Compute Sealed Results (336 Paired Tasks Across 3 Fresh Salts)
| Arm | `salt_main` | `salt_rep1` | `salt_rep2` | Total Solved | Total Evals |
|---|---:|---:|---:|---:|---:|
| `beam_ast_search` | 80/112 | 85/112 | 86/112 | **251/336 (74.7%)** | 63,717 |
| `compute_matched_frozen_champion` | 82/112 | 95/112 | 91/112 | **268/336 (79.8%)** | 98,354 |
| `compute_matched_greedy_opt` | 80/112 | 85/112 | 85/112 | **250/336 (74.4%)** | 64,065 |
| `e270_quotient_preimage_recursive_ast` | 101/112 | 104/112 | 111/112 | **316/336 (94.0%)** | 42,972 |
| `evolutionary_ast_search` | 80/112 | 85/112 | 85/112 | **250/336 (74.4%)** | 64,496 |
| `frozen_e243_champion` | 53/112 | 43/112 | 55/112 | **151/336 (44.9%)** | 109,820 |
| `frozen_e245_recursive_ast` | 51/112 | 53/112 | 61/112 | **165/336 (49.1%)** | 110,619 |
| `frozen_e248_champion_ast` | 57/112 | 61/112 | 66/112 | **184/336 (54.8%)** | 101,361 |
| `frozen_e258_champion_ast` | 60/112 | 73/112 | 72/112 | **205/336 (61.0%)** | 90,782 |
| `frozen_e262_champion_ast` | 80/112 | 85/112 | 85/112 | **250/336 (74.4%)** | 64,065 |
| `knowledge_enabled_nonrecursive_control` | 80/112 | 85/112 | 85/112 | **250/336 (74.4%)** | 64,065 |
| `no_knowledge_ablation` | 42/112 | 43/112 | 50/112 | **135/336 (40.2%)** | 113,883 |
| `random_ast_search` | 73/112 | 85/112 | 85/112 | **243/336 (72.3%)** | 66,380 |
| `strong_hand_designed_policy` | 52/112 | 51/112 | 60/112 | **163/336 (48.5%)** | 107,002 |

## 2. Per-Domain Breakdown (3 Seen-Family + 6 Completely Unseen Domains)
| Domain | E270 AST8 | Frozen E262 | Frozen E258 | Frozen E248 | Δ vs Strongest Frozen |
|---|---:|---:|---:|---:|---:|
| `algebra` | 34/36 | 16/36 | 10/36 | 2/36 | +0.5000 |
| `bool_circuit` | 29/36 | 29/36 | 17/36 | 13/36 | +0.0000 |
| `graph_rules` | 36/36 | 36/36 | 36/36 | 36/36 | +0.0000 |
| `grid_ca` | 36/36 | 30/36 | 21/36 | 21/36 | +0.1667 |
| `noninvertible_pipeline` | 36/36 | 4/36 | 4/36 | 4/36 | +0.8889 |
| `openworld_fsm` | 25/36 | 15/36 | 11/36 | 11/36 | +0.2778 |
| `perm_cipher` | 36/36 | 36/36 | 29/36 | 27/36 | +0.0000 |
| `pomdp_plan` | 48/48 | 48/48 | 48/48 | 48/48 | +0.0000 |
| `stack_vm` | 36/36 | 36/36 | 29/36 | 22/36 | +0.0000 |

## 3. Exact Global Holm-Bonferroni Contrasts (`H01`)
| Contrast | Score | Discordant | Δ | Raw p | Global Holm p |
|---|---|---|---:|---|---|
| `H01_vs_beam_ast` | 316/336 vs 251 | `+65/-0` | `+0.1935` | `2.711e-20` | `6.234e-19` |
| `H01_vs_compute_2x_frozen` | 316/336 vs 268 | `+48/-0` | `+0.1429` | `3.553e-15` | `6.395e-14` |
| `H01_vs_evolutionary_ast` | 316/336 vs 250 | `+66/-0` | `+0.1964` | `1.355e-20` | `3.795e-19` |
| `H01_vs_frozen_e243` | 316/336 vs 151 | `+165/-0` | `+0.4911` | `2.138e-50` | `7.270e-49` |
| `H01_vs_frozen_e245` | 316/336 vs 165 | `+151/-0` | `+0.4494` | `3.503e-46` | `1.121e-44` |
| `H01_vs_frozen_e248` | 316/336 vs 184 | `+132/-0` | `+0.3929` | `1.837e-40` | `5.694e-39` |
| `H01_vs_frozen_e258` | 316/336 vs 205 | `+111/-0` | `+0.3304` | `3.852e-34` | `1.156e-32` |
| `H01_vs_frozen_e262` | 316/336 vs 250 | `+66/-0` | `+0.1964` | `1.355e-20` | `3.795e-19` |
| `H01_vs_greedy_opt` | 316/336 vs 250 | `+66/-0` | `+0.1964` | `1.355e-20` | `3.795e-19` |
| `H01_vs_hand_designed` | 316/336 vs 163 | `+153/-0` | `+0.4554` | `8.758e-47` | `2.890e-45` |
| `H01_vs_no_knowledge` | 316/336 vs 135 | `+184/-3` | `+0.5387` | `5.557e-51` | `1.945e-49` |
| `H01_vs_nonrecursive_know` | 316/336 vs 250 | `+66/-0` | `+0.1964` | `1.355e-20` | `3.795e-19` |
| `H01_vs_random_ast` | 316/336 vs 243 | `+73/-0` | `+0.2173` | `1.059e-22` | `3.070e-21` |
| `H01_vs_strongest_frozen` | 316/336 vs 250 | `+66/-0` | `+0.1964` | `1.355e-20` | `3.795e-19` |
