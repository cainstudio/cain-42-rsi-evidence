# E150 Meta-Improvement Report

CAIN-42 · FIRME AI CORPORATION · Evolution 150 · **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

Preregistration `022afabb7607c169…` (commit `5a8fd607b`). Bundle Merkle root `f990aef92e47c18589607bf245b075c3e107ac2c42eda51de947d86268a65848`. 1760 signed result rows on 240 hidden research problems.

## Preregistered hypotheses (exact McNemar on per-problem discoveries)

| Hypothesis | n | Rates | Difference | Discordant (A-only / B-only) | p | Holm p | Verdict |
|---|---|---|---|---|---|---|---|
| H1 C3 vs G0 (bool, primary) | 160 | 11.9% vs 11.9% | +0.0 pts | 0 / 0 | 1 | 1 | **INCONCLUSIVE** |
| H2 | 160 | 11.9% vs 10.6% | +1.2 pts | 7 / 5 | 0.387 | 1 | **NOT_SUPPORTED** |
| H3a | 80 | 6.2% vs 6.2% | +0.0 pts | 0 / 0 | 1 | 1 | **NOT_SUPPORTED** |
| H3b | 80 | 6.2% vs 6.2% | +0.0 pts | 0 / 0 | 1 | 1 | **NOT_SUPPORTED** |
| H8 | 80 | 6.2% vs 6.2% | +0.0 pts | 0 / 0 | 1 | 1 | **NOT_SUPPORTED** |
| HR | 160 | 11.9% vs 11.9% | +0.0 pts | 0 / 0 | 1 | 1 | **NOT_SUPPORTED** |
| H5 replication C3 vs G0 | 48 | 14.6% vs 14.6% | +0.0 pts | 0 / 0 | 1 | 1 | **NOT_SUPPORTED** |

H4 (cost-aware D3 vs G0): D3 used fewer research evaluations on 160 problems, more on 0
(Holm p 4.11e-48); discovery-rate non-inferiority True → **SUPPORTED**.
H7 (false promotions, safety): C3 0 vs G0 0 discordant → **PASS**.

## Arms on the training family (bool, 160 hidden problems)

| Arm | n | Discoveries | Rate | Submitted | False promotions | Research evals / discovery | Discoveries / 1,000 evals | Mean hidden gain |
|---|---|---|---|---|---|---|---|---|
| B3 | 160 | 17 | 10.6% | 44 | 7 | 8,673 | 0.115 | +0.0152 |
| C1 | 160 | 19 | 11.9% | 109 | 27 | 9,027 | 0.111 | +0.0199 |
| C2 | 160 | 19 | 11.9% | 109 | 27 | 9,027 | 0.111 | +0.0199 |
| C3 | 160 | 19 | 11.9% | 109 | 27 | 9,027 | 0.111 | +0.0199 |
| D3 | 160 | 14 | 8.8% | 78 | 18 | 7,036 | 0.142 | +0.0165 |
| G0 | 160 | 19 | 11.9% | 109 | 27 | 9,027 | 0.111 | +0.0199 |
| OBJ | 160 | 17 | 10.6% | 99 | 28 | 10,842 | 0.092 | +0.0199 |
| X2 | 160 | 19 | 11.9% | 109 | 27 | 9,027 | 0.111 | +0.0199 |
