# E248 — Compositional Generalization & Multi-Mode Transfer Report (Track E, Gate G16)

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL** · **Verdict (`H03_compositional_generalization_8dom`):** **SUPPORTED** (`leakage_overlap = 0`)

- **vs E243 Baseline (180 tasks across 8 domains + hybrid):** 132/180 vs 82/180 (+57/-7, Δ=+0.2778, 95% CI [+0.2056, +0.3556], p=3.82e-11, Holm p=6.87e-10)
- **vs 2× Compute:** 132/180 vs 76/180 (+61/-5, Δ=+0.3111, 95% CI [+0.2333, +0.3833], p=1.32e-13, Holm p=2e-12)
- **vs Identity Transfer:** 132/180 vs 41/180 (+95/-4, Δ=+0.5056, 95% CI [+0.4278, +0.5833], p=6.19e-24, Holm p=0)
- **Brand-New Unseen Domain 8 (`stack_vm`, 48 tasks):** Strategy+Knowledge `15/48` · Pure Strategy Only `18/48` · Frozen E243 `18/48` · 2× Compute `18/48` · Identity `1/48`
