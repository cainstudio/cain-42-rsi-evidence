# CAIN-42 Evolution 262 — Recursive Self-Improvement (13 Arms × 8 Domains × 3 Fresh Salts)

**Legal Entity:** FIRME AI CORPORATION · **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**  
**Hypothesis H01 Verdict:** **`SUPPORTED`** · **Multigenerational Retention (H07):** **`SUPPORTED`**

## 1. 13-Arm Equal-Compute Sealed Results (300 Paired Tasks Across 3 Fresh Salts)
Every arm ran on the exact same domain evaluators (with E258's `grid_ca` opcode lookup fixed symmetrically for ALL 13 arms, including frozen `CHAMPION_E258_AST`).

| Arm | `salt_main` | `salt_rep1` | `salt_rep2` | Total Solved | Total Evals |
|---|---:|---:|---:|---:|---:|
| `beam_ast_search` | 61/100 | 65/100 | 68/100 | **194/300 (64.7%)** | 74,030 |
| `compute_matched_frozen_champion` | 72/100 | 75/100 | 72/100 | **219/300 (73.0%)** | 90,804 |
| `compute_matched_greedy_opt` | 67/100 | 70/100 | 68/100 | **205/300 (68.3%)** | 70,788 |
| `e262_capability_bridge_recursive_ast` | 88/100 | 90/100 | 96/100 | **274/300 (91.3%)** | 35,176 |
| `evolutionary_ast_search` | 67/100 | 70/100 | 62/100 | **199/300 (66.3%)** | 71,703 |
| `frozen_e243_champion` | 50/100 | 50/100 | 46/100 | **146/300 (48.7%)** | 91,933 |
| `frozen_e245_recursive_ast` | 55/100 | 54/100 | 55/100 | **164/300 (54.7%)** | 91,975 |
| `frozen_e248_champion_ast` | 58/100 | 62/100 | 56/100 | **176/300 (58.7%)** | 84,611 |
| `frozen_e258_champion_ast` | 67/100 | 70/100 | 68/100 | **205/300 (68.3%)** | 70,788 |
| `knowledge_enabled_nonrecursive_control` | 67/100 | 70/100 | 68/100 | **205/300 (68.3%)** | 70,788 |
| `no_knowledge_ablation` | 52/100 | 44/100 | 43/100 | **139/300 (46.3%)** | 94,723 |
| `random_ast_search` | 63/100 | 66/100 | 68/100 | **197/300 (65.7%)** | 72,122 |
| `strong_hand_designed_policy` | 58/100 | 58/100 | 55/100 | **171/300 (57.0%)** | 83,523 |

## 2. Per-Domain Sealed Breakdown (3 Seen-Family + 5 Unseen Domains)
| Domain | E262 AST7 | Frozen E258 | Frozen E248 | Frozen E245 | Δ vs Strongest Frozen |
|---|---:|---:|---:|---:|---:|
| `algebra` | 31/36 | 17/36 | 5/36 | 2/36 | +0.3889 |
| `bool_circuit` | 32/36 | 27/36 | 24/36 | 24/36 | +0.1389 |
| `graph_rules` | 36/36 | 36/36 | 36/36 | 36/36 | +0.0000 |
| `grid_ca` | 31/36 | 18/36 | 16/36 | 15/36 | +0.3611 |
| `openworld_fsm` | 29/36 | 11/36 | 11/36 | 8/36 | +0.5000 |
| `perm_cipher` | 31/36 | 20/36 | 18/36 | 16/36 | +0.3056 |
| `pomdp_plan` | 48/48 | 48/48 | 48/48 | 48/48 | +0.0000 |
| `stack_vm` | 36/36 | 28/36 | 18/36 | 15/36 | +0.2222 |

## 3. Global Holm-Bonferroni Contrasts (`H01`, Exact Unrounded p-Values)
| Contrast | Score | Discordant | Δ | 95% Bootstrap CI | Raw 1-sided p | Global Holm p |
|---|---|---|---:|---|---|---|
| `H01_vs_beam_ast` | 274/300 vs 194 | `+84/-4` | `+0.2667` | `[+0.2133, +0.3200]` | `7.902e-21` | `2.213e-19` |
| `H01_vs_compute_2x_frozen` | 274/300 vs 219 | `+59/-4` | `+0.1833` | `[+0.1367, +0.2333]` | `6.911e-14` | `1.244e-12` |
| `H01_vs_evolutionary_ast` | 274/300 vs 199 | `+77/-2` | `+0.2500` | `[+0.1967, +0.3000]` | `5.229e-21` | `1.517e-19` |
| `H01_vs_frozen_e243` | 274/300 vs 146 | `+133/-5` | `+0.4267` | `[+0.3667, +0.4833]` | `1.155e-33` | `3.928e-32` |
| `H01_vs_frozen_e245` | 274/300 vs 164 | `+114/-4` | `+0.3667` | `[+0.3067, +0.4267]` | `2.392e-29` | `7.893e-28` |
| `H01_vs_frozen_e248` | 274/300 vs 176 | `+101/-3` | `+0.3267` | `[+0.2633, +0.3800]` | `9.248e-27` | `2.867e-25` |
| `H01_vs_frozen_e258` | 274/300 vs 205 | `+71/-2` | `+0.2300` | `[+0.1833, +0.2800]` | `2.861e-19` | `7.152e-18` |
| `H01_vs_greedy_opt` | 274/300 vs 205 | `+71/-2` | `+0.2300` | `[+0.1800, +0.2800]` | `2.861e-19` | `7.152e-18` |
| `H01_vs_hand_designed` | 274/300 vs 171 | `+108/-5` | `+0.3433` | `[+0.2867, +0.4033]` | `1.416e-26` | `4.248e-25` |
| `H01_vs_no_knowledge` | 274/300 vs 139 | `+141/-6` | `+0.4500` | `[+0.3900, +0.5067]` | `7.394e-35` | `2.588e-33` |
| `H01_vs_nonrecursive_know` | 274/300 vs 205 | `+71/-2` | `+0.2300` | `[+0.1800, +0.2800]` | `2.861e-19` | `7.152e-18` |
| `H01_vs_random_ast` | 274/300 vs 197 | `+81/-4` | `+0.2567` | `[+0.2067, +0.3067]` | `5.499e-20` | `1.485e-18` |
| `H01_vs_strongest_frozen` | 274/300 vs 205 | `+71/-2` | `+0.2300` | `[+0.1833, +0.2800]` | `2.861e-19` | `7.152e-18` |
