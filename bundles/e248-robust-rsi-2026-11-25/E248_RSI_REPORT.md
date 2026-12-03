# E248 — Robust Recursive AST Research Intelligence Report (Tracks A & B, Gates G06–G11)

**Entity:** FIRME AI CORPORATION · **Status:** **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL** · `neural_weight_modification = false`

**Verdict (`H01_robust_recursive_ast_rsi`):** **NOT_SUPPORTED**  
**Strongest Frozen Predecessor (Sealed):** `frozen_e245_recursive_ast` · **All 3 Salts Positive:** `False` · **Unseen Domains (bool_circuit + grid_ca + stack_vm):** `54/108` vs `43/108` · **Max Per-Domain Regression:** `+0.0000`

## 1. All 11 Preregistered Comparison Arms (228 Sealed Tasks Across 6 Domains & 3 Fresh Salts)
| Arm | `salt_main` | `salt_rep1` | `salt_rep2` | Pooled Sealed | Total Search Evals |
|---|---:|---:|---:|---:|---:|
| `e248_ca_dgm_recursive_ast` | 56/76 | 35/76 | 49/76 | **140/228** | 54736 |
| `frozen_e243_champion` | 49/76 | 28/76 | 40/76 | **117/228** | 62059 |
| `frozen_e245_recursive_ast` | 53/76 | 35/76 | 39/76 | **127/228** | 60716 |
| `compute_matched_frozen_champion` | 53/76 | 35/76 | 40/76 | **128/228** | 71894 |
| `strong_hand_designed_policy` | 54/76 | 32/76 | 39/76 | **125/228** | 60723 |
| `compute_matched_greedy_opt` | 53/76 | 35/76 | 39/76 | **127/228** | 60716 |
| `random_ast_search` | 53/76 | 31/76 | 41/76 | **125/228** | 62634 |
| `evolutionary_ast_search` | 52/76 | 35/76 | 43/76 | **130/228** | 57603 |
| `beam_ast_search` | 53/76 | 30/76 | 43/76 | **126/228** | 61382 |
| `knowledge_enabled_nonrecursive_control` | 53/76 | 35/76 | 39/76 | **127/228** | 60716 |
| `no_knowledge_ablation` | 48/76 | 31/76 | 39/76 | **118/228** | 66114 |

## 2. Paired Confirmatory Contrasts (Global Holm-Bonferroni Across 24 Contrasts)
- **`H01_vs_strongest_frozen`:** 140/228 vs 127/228 (+16/-3, Δ=+0.0570, 95% CI [+0.0219, +0.0965], p=2.21e-03, Holm p=0.0155)
- **`H01_vs_frozen_e243`:** 140/228 vs 117/228 (+24/-1, Δ=+0.1009, 95% CI [+0.0614, +0.1447], p=7.75e-07, Holm p=1.16e-05)
- **`H01_vs_frozen_e245`:** 140/228 vs 127/228 (+16/-3, Δ=+0.0570, 95% CI [+0.0219, +0.0921], p=2.21e-03, Holm p=0.0155)
- **`H01_vs_compute_2x_frozen`:** 140/228 vs 128/228 (+15/-3, Δ=+0.0526, 95% CI [+0.0175, +0.0921], p=3.77e-03, Holm p=0.0155)
- **`H01_vs_greedy_opt`:** 140/228 vs 127/228 (+16/-3, Δ=+0.0570, 95% CI [+0.0219, +0.0921], p=2.21e-03, Holm p=0.0155)
- **`H01_vs_random_ast`:** 140/228 vs 125/228 (+19/-4, Δ=+0.0658, 95% CI [+0.0263, +0.1096], p=1.30e-03, Holm p=0.0104)
- **`H01_vs_evolutionary_ast`:** 140/228 vs 130/228 (+17/-7, Δ=+0.0439, 95% CI [+0.0044, +0.0877], p=3.20e-02, Holm p=0.032)
- **`H01_vs_beam_ast`:** 140/228 vs 126/228 (+20/-6, Δ=+0.0614, 95% CI [+0.0175, +0.1053], p=4.68e-03, Holm p=0.0155)
- **`H01_vs_hand_designed`:** 140/228 vs 125/228 (+15/-0, Δ=+0.0658, 95% CI [+0.0351, +0.1009], p=3.05e-05, Holm p=0.000305)
- **`H01_vs_nonrecursive_know`:** 140/228 vs 127/228 (+16/-3, Δ=+0.0570, 95% CI [+0.0219, +0.0965], p=2.21e-03, Holm p=0.0155)
- **`H01_vs_no_knowledge`:** 140/228 vs 118/228 (+29/-7, Δ=+0.0965, 95% CI [+0.0482, +0.1447], p=1.56e-04, Holm p=0.00141)

## 3. Per-Domain Sealed Breakdown & Regression Audit
| Domain | E248 Recursive AST | Frozen E243 | Frozen E245 | Delta vs Strongest Frozen |
|---|---:|---:|---:|---:|
| `algebra` | 2/36 | 1/36 | 1/36 | `+0.0278` |
| `bool_circuit` | 19/36 | 17/36 | 19/36 | `+0.0000` |
| `graph_rules` | 36/36 | 35/36 | 35/36 | `+0.0278` |
| `grid_ca` | 17/36 | 18/36 | 17/36 | `+0.0000` |
| `pomdp_plan` | 48/48 | 33/48 | 48/48 | `+0.0000` |
| `stack_vm` | 18/36 | 13/36 | 7/36 | `+0.3056` |
