# E240 — Cross-Domain Knowledge & Learning-Procedure Transfer Report (Gates G06 & G07)

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

E240 strictly separates **content/abstraction transfer (G06)** from **learning-procedure transfer (G07)**.

## G06 — Frozen Structural Knowledge Transfer (Graph Rules + Modular Algebra)
- **Leakage Audit:** `leakage_overlap = 0` across all 3 salts.
- **Aligned vs Identity Transfer:** 57/120 vs 47/120 (+19/-9, Δ=+0.083, 95% CI [+0.000, +0.167], p=4.36e-02) (Holm p = `0.261475659907`).
- **Aligned vs Random Mapping:** 57/120 vs 49/120 (+15/-7, Δ=+0.067, 95% CI [-0.008, +0.142], p=6.69e-02) (Holm p = `0.304361852708`).
- **Aligned vs 2× Compute Scratch:** 57/120 vs 44/120 (+19/-6, Δ=+0.108, 95% CI [+0.033, +0.192], p=7.32e-03) (Holm p = `0.051216542721`).
- **Honest Scope Finding (Shared vs Target-Only):** Aligned solved `38/72` shared-concept tasks and `19/48` target-only new-concept tasks across 3 salts — confirming transfer predominantly reuses aligned source abstractions rather than inventing novel concepts automatically.

## G07 — Frozen Learning-Procedure Transfer (Algebra+Graphs → Unseen Sequence DSL + POMDP Planning)
- **Domain Content Transferred:** `0 bytes` (only the `StrategyGenome` hyperparameter/algorithmic procedure selected on Algebra+Graphs).
- **Transferred Procedure vs Fixed Baseline:** 87/126 vs 39/126 (+50/-2, Δ=+0.381, 95% CI [+0.286, +0.468], p=3.06e-13) (Holm p = `5e-12`).
- **Transferred Procedure vs Random Procedure:** 87/126 vs 46/126 (+46/-5, Δ=+0.325, 95% CI [+0.230, +0.421], p=1.16e-09) (Holm p = `1.746e-08`).
- **Transferred Procedure vs 2× Compute Baseline:** 87/126 vs 39/126 (+50/-2, Δ=+0.381, 95% CI [+0.286, +0.468], p=3.06e-13) (Holm p = `5e-12`).
