# E240 — Continual Learning & Retention Report (Gate G05)

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

Sequential 5-stage curriculum (`S1_algebra_1 → S2_graph_1 → S3_sequence_1 → S4_algebra_2 → S5_graph_2`) across 3 fresh pre-committed salts (240 total sealed evaluation tasks):

- **KnowledgeOrganism vs Replace Baseline:** 122/240 vs 119/240 (+6/-3, Δ=+0.013, 95% CI [-0.013, +0.037], p=2.54e-01) (Holm p = `0.58154296875`).
- **KnowledgeOrganism vs Naive Accumulation (Retrieval Competition):** 122/240 vs 98/240 (+29/-5, Δ=+0.100, 95% CI [+0.054, +0.146], p=1.93e-05) (Holm p = `0.000212069834`).
- **KnowledgeOrganism vs 2× Compute Stateless Scratch:** 122/240 vs 118/240 (+8/-4, Δ=+0.017, 95% CI [-0.008, +0.046], p=1.94e-01) (Holm p = `0.58154296875`).
- **Mean Backward Transfer (BWT / Forgetting):** KnowledgeOrganism `+0.0000` vs Replace `+0.0500`.
