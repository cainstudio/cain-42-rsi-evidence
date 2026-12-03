# E245 — Champion-Initialized Multigeneration Recursive Research Improvement Report (Tracks A & C, Gates G07–G09)

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL** (`neural_weight_modification = false`)

**Verdict (`H01_champion_ast_rsi`):** **NOT_SUPPORTED**  
- vs Strongest Frozen Champion (`E243`): 103/168 vs 95/168 (+15/-7, Δ=+0.048, 95% CI [-0.006, +0.107], p=6.69e-02) · Holm p = `0.334501266479`
- vs Frozen `E240`: 103/168 vs 77/168 (+34/-8, Δ=+0.155, 95% CI [+0.083, +0.226], p=3.44e-05) · Holm p = `0.00027508446`
- vs 2× Compute Champion: 103/168 vs 95/168 (+15/-7, Δ=+0.048, 95% CI [-0.006, +0.107], p=6.69e-02) · Holm p = `0.334501266479`
- vs Greedy Fixed-Param Search: 103/168 vs 96/168 (+15/-8, Δ=+0.042, 95% CI [-0.012, +0.095], p=1.05e-01) · Holm p = `0.334501266479`
- vs Random AST Search: 103/168 vs 94/168 (+17/-8, Δ=+0.054, 95% CI [-0.006, +0.113], p=5.39e-02) · Holm p = `0.32325643301`
- vs Evolutionary AST Search: 103/168 vs 97/168 (+15/-9, Δ=+0.036, 95% CI [-0.018, +0.095], p=1.54e-01) · Holm p = `0.334501266479`
- vs Beam AST Optimizer: 103/168 vs 95/168 (+15/-7, Δ=+0.048, 95% CI [-0.006, +0.107], p=6.69e-02) · vs No-Knowledge Ablation: 103/168 vs 96/168 (+15/-8, Δ=+0.042, 95% CI [-0.012, +0.095], p=1.05e-01)
- Positive sealed generation steps from Strongest Champion per salt: `[1, 1, 1]`

## All 10 Comparison Arms (Sealed 5 Domains Including Unseen `bool_circuit` & Brand-New `grid_ca`)
- Frozen `E240` Champion: **77/168**
- Frozen `E243` Champion: **95/168**
- Compute-Matched 2× Champion: **95/168**

| Evolved Arm (Initialized from Strongest Champion) | salt_main | salt_rep1 | salt_rep2 | Pooled Sealed | AST Parsimony | Diversity |
|---|---|---|---|---|---|---|
| `recursive_ast_with_knowledge` | 34/56 | 32/56 | 37/56 | **103/168** | 30 nodes | 4 unique |
| `recursive_ast_from_champion` | 32/56 | 30/56 | 33/56 | **95/168** | 16 nodes | 3 unique |
| `recursive_ast_no_knowledge` | 33/56 | 30/56 | 33/56 | **96/168** | 16 nodes | 8 unique |
| `beam_ast_optimizer` | 32/56 | 30/56 | 33/56 | **95/168** | 16 nodes | 13 unique |
| `evolutionary_ast_search` | 32/56 | 31/56 | 34/56 | **97/168** | 16 nodes | 11 unique |
| `random_ast_search` | 33/56 | 27/56 | 34/56 | **94/168** | 16 nodes | 13 unique |
| `greedy_param_search` | 33/56 | 30/56 | 33/56 | **96/168** | 16 nodes | 10 unique |
