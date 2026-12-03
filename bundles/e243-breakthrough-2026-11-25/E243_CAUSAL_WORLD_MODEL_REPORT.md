# E243 — Causal World Model Intervention Superiority Report (Track D, Gate G12)

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict (`H05_causal_intervention_superiority`):** **NOT_SUPPORTED**  
Environment: 48 total 12-node SCMs (16/salt) with **2 unobserved hidden confounders**, heterogeneous intervention costs, delayed length-4 chains, and scarce budget = **4/11 nodes**.

- **Causal-Graph-Guided vs Random Interventions (Primary Breakthrough Test):** mean 3.2800 vs 2.6798 (Δ=+0.6002, 95% CI [+0.2473, +0.9892], p=1.18e-04) · Holm p = `0.001416116796`
- **Causal-Graph-Guided vs Observation-Only:** mean 2.9457 vs 2.6798 (Δ=+0.2659, 95% CI [-0.2427, +0.7284], p=2.79e-02) · Holm p = `0.13059746474`
- **Active Model Revision vs Frozen Model Post-Shift:** mean 4.0344 vs 2.5810 (Δ=+1.4534, 95% CI [+0.7119, +2.2281], p=3.12e-04) · Holm p = `0.002812178463`
- **Uncertainty Calibration (all 3 salts):** `[{'confident_regime_mae': 0.348, 'flagged_unreliable_mae': 2.8641, 'calibrated': True}, {'confident_regime_mae': 0.3337, 'flagged_unreliable_mae': 2.9639, 'calibrated': True}, {'confident_regime_mae': 0.3452, 'flagged_unreliable_mae': 3.295, 'calibrated': True}]`

| Causal Policy | Mean Interventional MAE (3 Salts) |
|---|---|
| `causal_graph_guided` | **2.6798** |
| `eig_guided` | **2.7146** |
| `compute_matched_base` | **3.1734** |
| `random_interventions` | **3.28** |
| `observation_only` | **2.9457** |
| `active_model_revision` | **2.581** |
| `frozen_causal_model` | **4.0344** |
