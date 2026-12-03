# E240 — Recursive Self-Improvement & Distribution-Shift Report (Gates G09, G10, G11)

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Honest RSI Scope:** E240 tests bounded strategy-genome RSI (`StrategyGenome` evolution with dev-only selection + protected regression gating, zero neural weight updates) across 5 generations (`G0→G4`) on 3 fresh salts.

## Confirmatory Contrasts (Pooled Across 3 Salts)
- **DGM-Archive Final vs Frozen G0:** 70/144 vs 47/144 (+25/-2, Δ=+0.160, 95% CI [+0.090, +0.222], p=2.82e-06) (Holm p = `3.6709011e-05`)
- **DGM-Archive Final vs Random Search:** 70/144 vs 74/144 (+5/-9, Δ=-0.028, 95% CI [-0.076, +0.021], p=9.10e-01) (Holm p = `0.910217285156`)
- **DGM-Archive Final vs 2× Compute G0:** 70/144 vs 47/144 (+25/-2, Δ=+0.160, 95% CI [+0.090, +0.222], p=2.82e-06) (Holm p = `3.6709011e-05`)
- **DGM-Archive Final vs Greedy Lineage:** 70/144 vs 77/144 (+5/-12, Δ=-0.049, 95% CI [-0.104, +0.007], p=9.75e-01)
- **Distribution Shift Stress (G11 — Depth-6, Denser Graphs, 100% Shifted POMDP):**
  - Archive vs Frozen G0: 57/126 vs 46/126 (+13/-2, Δ=+0.087, 95% CI [+0.032, +0.151], p=3.69e-03) (Holm p = `0.033233642578`)
  - Archive vs 2× Compute G0: 57/126 vs 46/126 (+13/-2, Δ=+0.087, 95% CI [+0.032, +0.151], p=3.69e-03) (Holm p = `0.033233642578`)

## Generation Curves & Saturation Analysis
- `salt_main`: Archive G0→G4 sealed curve `[19, 24, 24, 24, 24]` (positive steps=1, saturation_gen=2, archive_size=12) · Greedy `[19, 25, 27, 27, 27]` · Frozen G0 `19` · 2× G0 `19`
- `salt_rep1`: Archive G0→G4 sealed curve `[17, 18, 25, 25, 25]` (positive steps=2, saturation_gen=3, archive_size=12) · Greedy `[17, 17, 25, 25, 27]` · Frozen G0 `17` · 2× G0 `17`
- `salt_rep2`: Archive G0→G4 sealed curve `[11, 14, 19, 21, 21]` (positive steps=3, saturation_gen=4, archive_size=14) · Greedy `[11, 23, 23, 23, 23]` · Frozen G0 `11` · 2× G0 `11`

**Bottleneck & Honesty Note:** Once the finite `StrategyGenome` parameter space approaches its local optimum (typically by G2–G3), further generations saturate cleanly. Open-ended self-rewriting of arbitrary code or neural weights is NOT claimed.
