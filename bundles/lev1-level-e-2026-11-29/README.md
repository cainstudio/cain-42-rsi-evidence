# LEV-1 — does an improved research process produce better later improvements?

**Verdict: NOT_SUPPORTED** (preregistered; none of H1-H5 passed after Holm correction).

| Arm | Mean sealed AUC | Later gain (gen 3→6) |
|---|---|---|
| R0 | 0.4132 | 0.1966 |
| R1 | 0.426 | 0.2122 |
| R2 | 0.423 | 0.2253 |
| RAND1 | 0.4112 | 0.1693 |
| RAND2 | 0.3765 | 0.2096 |
| EXH | 0.4429 | 0.2539 |

- R1 (one meta-step) vs R0: +0.013 AUC, 8 of 10 lineages better, p=0.055 — direction positive, not significant, below the 0.03 effect bar.
- R2 (R1 improved again) vs R1: −0.003, 2 of 6 better — no third-order effect.
- Exhaustive meta-search (EXH, 3x budget) was best overall (0.443), so the measured lever is more search of a declared space, not recursion.

Run `python3 -I verify_lev1_offline.py .` — exit 0 means every number above was recomputed from LEV1_ROWS.json.

AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL
