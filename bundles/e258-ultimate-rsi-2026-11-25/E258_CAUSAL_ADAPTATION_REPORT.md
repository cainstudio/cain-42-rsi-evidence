# E258 — Robust Causal World-Model Adaptation Report (Track D, Gates G13–G15)

**Entity:** FIRME AI CORPORATION · **Status:** **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**D1 Failure Reproduction (`G13`):** E245 active revision MAE `3.5427` vs frozen `2.2185` (degradation `+1.3242`, `reproduced=True`).  
**Verdict (`H02_robust_causal_bma_adaptation`):** **SUPPORTED** (96 12-node 3-confounder SCMs across 4 shift regimes & 3 fresh salts, cost budget `7.5`).
- **vs Obs-Only:** MAE 1.6158 vs 2.9884 (Δ=+1.3726, 95% CI [+1.1409, +1.6097], wins=84/96, p=2.06e-14, Holm p=0)
- **vs Random:** MAE 1.6158 vs 2.8129 (Δ=+1.1972, 95% CI [+0.8567, +1.5644], wins=82/96, p=2.06e-11, Holm p=1.65e-10)
- **vs Frozen Stale:** MAE 1.6158 vs 1.9545 (Δ=+0.3387, 95% CI [+0.1586, +0.5101], wins=62/96, p=5.95e-04, Holm p=0.00119)
- **vs E245 Naive:** MAE 1.6158 vs 2.4805 (Δ=+0.8647, 95% CI [+0.5768, +1.1339], wins=71/96, p=5.84e-09, Holm p=2.92e-08)
- **vs Ridge Shrinkage:** MAE 1.6158 vs 1.7969 (Δ=+0.1811, 95% CI [+0.0697, +0.2985], wins=53/96, p=3.54e-03, Holm p=0.00354)
- **Shift Detection Accuracy:** `[0.7812, 0.8125, 0.6875]` · **Unsupported Updates Refused:** `114`
- **Calibration (3/3 salts):** `[{'calibrated': True, 'confident_mae': 1.2545, 'unreliable_mae': 2.3718}, {'calibrated': True, 'confident_mae': 1.0499, 'unreliable_mae': 3.0325}, {'calibrated': True, 'confident_mae': 0.9959, 'unreliable_mae': 2.2661}]`

| Regime | Obs-Only | Random | Frozen Stale | E245 Naive | Ridge | **E258 BMA Adapter** |
|---|---:|---:|---:|---:|---:|---:|
| `abrupt_single` | 3.2869 | 3.395 | 2.0633 | 3.1646 | 2.0474 | **1.6166** |
| `null_no_shift` | 2.9078 | 2.0518 | 1.4301 | 1.8662 | 1.1143 | **1.165** |
| `gradual_sparse` | 2.4007 | 2.2448 | 1.4059 | 1.8097 | 1.4771 | **1.4052** |
| `multi_severe` | 3.3582 | 3.5601 | 2.9185 | 3.0815 | 2.5489 | **2.2763** |
