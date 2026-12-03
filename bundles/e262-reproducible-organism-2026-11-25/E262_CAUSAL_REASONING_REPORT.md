# CAIN-42 Evolution 262 — General Causal World Model (Sparse-Shift BMA + Pearl 3-Rung + Dynamics)

**Legal Entity:** FIRME AI CORPORATION · **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**  
**Hypothesis H03 Verdict:** **`SUPPORTED`**  
**E245 Post-Shift Failure Regression Reproduced:** `True` (E245 naive MAE `2.7627` vs frozen `2.311`)

## 1. Confirmatory Causal Contrasts (96 BMA Worlds + 108 Pearl 3-Rung Worlds + 54 Delayed/Feedback Worlds)
| Contrast | Baseline MAE | E262 MAE | Improvement Δ | Raw 1-sided p | Global Holm p |
|---|---:|---:|---:|---|---|
| `H03_causal_e245rev_vs_bma` | `2.3182` | `1.5694` | `+0.7488` | `8.306e-07` | `4.153e-06` |
| `H03_causal_frozen_vs_bma` | `2.0794` | `1.5694` | `+0.5099` | `1.644e-06` | `6.577e-06` |
| `H03_causal_obs_vs_bma` | `3.0247` | `1.5694` | `+1.4553` | `5.393e-16` | `1.025e-14` |
| `H03_causal_rand_vs_bma` | `2.9604` | `1.5694` | `+1.3909` | `6.017e-11` | `7.822e-10` |
| `H03_causal_ridge_vs_bma` | `1.7904` | `1.5694` | `+0.2210` | `0.000321` | `0.000321` |
| `H03_delayed_feedback_causal_vs_lag0` | `1.1361` | `0.1409` | `+0.9951` | `8.128e-11` | `9.754e-10` |
| `H03_pearl_rung2_do_vs_obs` | `1.9386` | `0.5888` | `+1.3498` | `1.460e-19` | `3.797e-18` |
| `H03_pearl_rung3_cf_vs_do_only` | `2.0575` | `0.5431` | `+1.5143` | `7.509e-14` | `1.277e-12` |

## 2. Calibration, Null-Shift Stability & 5-Action Adaptive Update Policy
- Null-shift BMA MAE: `1.1529` vs Frozen `1.582` (within `<= +0.15` stability guard).
- Uncertainty calibrated on 3/3 salts: `True`.
- All 5 update-policy actions exercised (`update_immediately`, `gather_more_evidence`, `preserve_existing`, `maintain_competing_bma`, `abstain_insufficient_evidence`): `True`.
