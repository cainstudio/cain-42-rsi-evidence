# E245 — Causal World Model Completion Report (Track G, Gate G14)

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict (`H05_causal_world_model_complete`):** **NOT_SUPPORTED**  
Environment: 72 total 12-node SCMs (24/salt) with **3 strong hidden confounders** and **strict equal monetary cost budget (`7.5` units)**.
- **Cost-Aware Causal vs Observation-Only:** mean 2.7350 vs 1.7714 (Δ=+0.9636, 95% CI [+0.7840, +1.1394], p=3.18e-11) · Holm p = `4.46e-10`
- **Cost-Aware Causal vs Random Cost-Matched Interventions:** mean 2.1951 vs 1.7714 (Δ=+0.4237, 95% CI [+0.1612, +0.6887], p=3.68e-05) · Holm p = `0.00027508446`
- **Active Revision vs Frozen Post-Shift:** mean 2.3166 vs 3.6953 (Δ=-1.3787, 95% CI [-1.8814, -0.8749], p=1.00e+00) · Holm p = `0.999991724875`
- **Uncertainty Calibration (all 3 salts):** `[{'confident_mae': 0.6074, 'unreliable_mae': 1.6961, 'calibrated': True}, {'confident_mae': 0.5891, 'unreliable_mae': 1.7586, 'calibrated': True}, {'confident_mae': 0.5896, 'unreliable_mae': 2.0316, 'calibrated': True}]`
