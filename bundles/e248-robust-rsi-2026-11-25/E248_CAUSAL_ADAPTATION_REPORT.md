# E248 — Robust Causal World-Model Adaptation Report (Track D, Gates G13–G15)

**Entity:** FIRME AI CORPORATION · **Status:** **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**D1 E245 Failure Reproduction (`G13`):** Reproduced verbatim on 24 fresh 12-node 3-confounder SCMs — E245 amnesiac active revision MAE `2.9873` vs frozen `2.8175` (degradation `+0.1698`, `failure_reproduced = True`).

**Verdict (`H02_robust_causal_bma_adaptation`):** **SUPPORTED** (96 12-node 3-confounder SCMs across 4 shift regimes & 3 fresh salts, strict equal cost budget `7.5`).
- **vs Observation-Only:** MAE 1.5712 vs 2.9675 (Δ=+1.3964, 95% CI [+1.1992, +1.5922], wins=89/96, p=4.00e-16, Holm p=0)
- **vs Random Cost-Matched:** MAE 1.5712 vs 3.1408 (Δ=+1.5697, 95% CI [+1.2409, +1.9242], wins=82/96, p=4.89e-14, Holm p=1e-12)
- **vs Frozen Stale Model:** MAE 1.5712 vs 1.9775 (Δ=+0.4063, 95% CI [+0.2276, +0.5859], wins=63/96, p=7.57e-06, Holm p=9.08e-05)
- **vs E245 Naive Active Revision:** MAE 1.5712 vs 2.5650 (Δ=+0.9939, 95% CI [+0.6538, +1.3545], wins=68/96, p=2.69e-07, Holm p=4.31e-06)
- **vs Ridge Shrinkage Revision:** MAE 1.5712 vs 1.8674 (Δ=+0.2962, 95% CI [+0.1720, +0.4246], wins=65/96, p=1.27e-05, Holm p=0.000139)
- **Shift Detection Accuracy per Salt:** `[0.8125, 0.8125, 0.7812]` · **Total Unsupported Updates Refused:** `121`
- **Uncertainty Calibration per Salt:** `[{'calibrated': True, 'confident_mae': 1.0994, 'unreliable_mae': 2.6471}, {'calibrated': True, 'confident_mae': 1.1911, 'unreliable_mae': 2.4762}, {'calibrated': True, 'confident_mae': 1.0318, 'unreliable_mae': 2.5249}]`

## Mean Post-Shift MAE by Regime (Lower Is Better, Equal Cost Budget = 7.5)
| Regime | Obs-Only | Random | Frozen Stale | E245 Naive | Ridge Shrinkage | **E248 BMA Adapter** |
|---|---:|---:|---:|---:|---:|---:|
| `abrupt_single` | 3.4357 | 3.3452 | 1.963 | 2.9762 | 1.8541 | **1.6906** |
| `null_no_shift` | 2.7124 | 2.6836 | 1.4287 | 2.05 | 1.3093 | **1.2567** |
| `gradual_sparse` | 2.5662 | 2.7415 | 1.423 | 1.8843 | 1.4069 | **1.2224** |
| `multi_severe` | 3.1558 | 3.7931 | 3.0951 | 3.3494 | 2.8991 | **2.1149** |
