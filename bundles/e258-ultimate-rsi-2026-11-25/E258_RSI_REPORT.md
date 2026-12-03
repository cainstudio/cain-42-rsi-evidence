# E258 — Ultimate Bidirectional MITM Recursive AST Report (Tracks A & B, Gates G06–G11)

**Entity:** FIRME AI CORPORATION · **Status:** **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL** · `neural_weight_modification = false`

**Verdict (`H01_island_mitm_recursive_ast_rsi`):** **SUPPORTED**  
**Strongest Frozen Predecessor:** `frozen_e248_champion_ast` · **All 3 Salts Positive:** `True` · **4 Unseen Domains (`bool_circuit + grid_ca + stack_vm + perm_cipher`):** `105/144` vs `76/144` · **Max Per-Domain Regression:** `+0.0000`

## 1. All 12 Preregistered Comparison Arms (264 Sealed Tasks Across 7 Domains & 3 Fresh Salts)
| Arm | `salt_main` | `salt_rep1` | `salt_rep2` | Pooled Sealed | Total Search Evals |
|---|---:|---:|---:|---:|---:|
| `e258_island_mitm_recursive_ast` | 70/88 | 77/88 | 76/88 | **223/264** | 38649 |
| `frozen_e248_champion_ast` | 57/88 | 59/88 | 57/88 | **173/264** | 64352 |
| `frozen_e245_recursive_ast` | 45/88 | 48/88 | 47/88 | **140/264** | 76301 |
| `frozen_e243_champion` | 49/88 | 50/88 | 42/88 | **141/264** | 78198 |
| `compute_matched_frozen_champion` | 61/88 | 61/88 | 59/88 | **181/264** | 94556 |
| `strong_hand_designed_policy` | 58/88 | 72/88 | 56/88 | **186/264** | 59020 |
| `compute_matched_greedy_opt` | 57/88 | 59/88 | 57/88 | **173/264** | 64352 |
| `random_ast_search` | 50/88 | 59/88 | 57/88 | **166/264** | 66427 |
| `evolutionary_ast_search` | 57/88 | 59/88 | 47/88 | **163/264** | 68537 |
| `beam_ast_search` | 57/88 | 68/88 | 47/88 | **172/264** | 64912 |
| `knowledge_enabled_nonrecursive_control` | 57/88 | 59/88 | 57/88 | **173/264** | 64352 |
| `no_knowledge_ablation` | 37/88 | 41/88 | 41/88 | **119/264** | 81435 |

## 2. Paired Confirmatory Contrasts (Global Holm-Bonferroni Across 25 Contrasts)
- **`H01_vs_strongest_frozen`:** 223/264 vs 173/264 (+50/-0, Δ=+0.1894, 95% CI [+0.1402, +0.2386], p=8.88e-16, Holm p=0)
- **`H01_vs_frozen_e248`:** 223/264 vs 173/264 (+50/-0, Δ=+0.1894, 95% CI [+0.1439, +0.2386], p=8.88e-16, Holm p=0)
- **`H01_vs_frozen_e245`:** 223/264 vs 140/264 (+87/-4, Δ=+0.3144, 95% CI [+0.2538, +0.3750], p=1.13e-21, Holm p=0)
- **`H01_vs_frozen_e243`:** 223/264 vs 141/264 (+84/-2, Δ=+0.3106, 95% CI [+0.2538, +0.3674], p=4.84e-23, Holm p=0)
- **`H01_vs_compute_2x_frozen`:** 223/264 vs 181/264 (+44/-2, Δ=+0.1591, 95% CI [+0.1136, +0.2083], p=1.54e-11, Holm p=1.38e-10)
- **`H01_vs_greedy_opt`:** 223/264 vs 173/264 (+50/-0, Δ=+0.1894, 95% CI [+0.1439, +0.2386], p=8.88e-16, Holm p=0)
- **`H01_vs_random_ast`:** 223/264 vs 166/264 (+58/-1, Δ=+0.2159, 95% CI [+0.1667, +0.2652], p=1.04e-16, Holm p=0)
- **`H01_vs_evolutionary_ast`:** 223/264 vs 163/264 (+60/-0, Δ=+0.2273, 95% CI [+0.1780, +0.2803], p=8.67e-19, Holm p=0)
- **`H01_vs_beam_ast`:** 223/264 vs 172/264 (+52/-1, Δ=+0.1932, 95% CI [+0.1439, +0.2424], p=6.00e-15, Holm p=0)
- **`H01_vs_hand_designed`:** 223/264 vs 186/264 (+40/-3, Δ=+0.1402, 95% CI [+0.0985, +0.1856], p=1.51e-09, Holm p=9.06e-09)
- **`H01_vs_nonrecursive_know`:** 223/264 vs 173/264 (+50/-0, Δ=+0.1894, 95% CI [+0.1439, +0.2348], p=8.88e-16, Holm p=0)
- **`H01_vs_no_knowledge`:** 223/264 vs 119/264 (+104/-0, Δ=+0.3939, 95% CI [+0.3333, +0.4508], p=4.93e-32, Holm p=0)

## 3. Per-Domain Sealed Breakdown & Zero-Regression Audit
| Domain | E258 MITM AST | Frozen E248 | Frozen E245 | Frozen E243 | Delta vs Strongest Frozen |
|---|---:|---:|---:|---:|---:|
| `algebra` | 34/36 | 13/36 | 5/36 | 11/36 | `+0.5833` |
| `bool_circuit` | 17/36 | 10/36 | 15/36 | 13/36 | `+0.1944` |
| `graph_rules` | 36/36 | 36/36 | 36/36 | 36/36 | `+0.0000` |
| `grid_ca` | 16/36 | 16/36 | 4/36 | 3/36 | `+0.0000` |
| `perm_cipher` | 36/36 | 26/36 | 22/36 | 24/36 | `+0.2778` |
| `pomdp_plan` | 48/48 | 48/48 | 48/48 | 33/48 | `+0.0000` |
| `stack_vm` | 36/36 | 24/36 | 10/36 | 21/36 | `+0.3333` |
