# E243 — Controlled Recursive Research-Process Improvement Report (Track E, Gates G09–G11)

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL** (`neural_weight_modification = false`)

**Verdict (`H06_recursive_research_improvement`):** **NOT_SUPPORTED**  
- vs Frozen Original G0: 80/162 vs 48/162 (+33/-1, Δ=+0.198, 95% CI [+0.136, +0.259], p=2.04e-09) · Holm p = `3.2596e-08`
- vs Frozen E240: 80/162 vs 94/162 (+5/-19, Δ=-0.086, 95% CI [-0.148, -0.031], p=9.99e-01) · Holm p = `1.0`
- vs 2× Compute E240: 80/162 vs 94/162 (+5/-19, Δ=-0.086, 95% CI [-0.148, -0.031], p=9.99e-01) · Holm p = `1.0`
- vs Greedy Optimizer: 80/162 vs 82/162 (+5/-7, Δ=-0.012, 95% CI [-0.056, +0.031], p=8.06e-01) · Holm p = `1.0`
- vs Random Search: 80/162 vs 69/162 (+19/-8, Δ=+0.068, 95% CI [+0.012, +0.136], p=2.61e-02) · Holm p = `0.13059746474`
- vs Evolutionary Search: 80/162 vs 79/162 (+9/-8, Δ=+0.006, 95% CI [-0.049, +0.056], p=5.00e-01) · vs Recursive No-Knowledge Ablation: 80/162 vs 81/162 (+5/-6, Δ=-0.006, 95% CI [-0.049, +0.031], p=7.26e-01)
- Positive sealed generation steps per salt (`G0→G5`): `[2, 2, 2]`

## All 9 Comparison Groups (Sealed Multi-Domain + Unseen Boolean Circuits)
- Frozen Original G0: **48/162**
- Frozen E240: **94/162**
- Compute-Matched 2× E240: **94/162**

| Optimizer (5 Generations) | salt_main | salt_rep1 | salt_rep2 | Pooled Sealed | Unseen Bool Circuit |
|---|---|---|---|---|---|
| `recursive_with_knowledge` | 27/54 | 28/54 | 25/54 | **80/162** | 6/30 |
| `recursive_no_knowledge` | 26/54 | 25/54 | 30/54 | **81/162** | 6/30 |
| `archive` | 33/54 | 21/54 | 25/54 | **79/162** | 7/30 |
| `evolutionary` | 23/54 | 28/54 | 28/54 | **79/162** | 6/30 |
| `greedy` | 26/54 | 28/54 | 28/54 | **82/162** | 7/30 |
| `random` | 34/54 | 21/54 | 14/54 | **69/162** | 7/30 |
