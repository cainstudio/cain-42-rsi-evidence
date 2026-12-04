# E150 Generalization Report

CAIN-42 · FIRME AI CORPORATION · Evolution 150 · **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

Unfamiliar families never used during chain generation: `bool_F4` (4-input rules, budgets 8–12) and `thr` (2D threshold
laws). External benchmarks (AI4AI-Bench, RSIBench-Data, SWE-bench Verified, OSWorld, PaperBench, MLE-bench) are **BLOCKED**:
no official harness, dataset or credentials on this host, and the object agent is not a coding or desktop agent.

## bool_F4

| Arm | n | Discoveries | Rate | Submitted | False promotions | Research evals / discovery | Discoveries / 1,000 evals | Mean hidden gain |
|---|---|---|---|---|---|---|---|---|
| B3 | 48 | 2 | 4.2% | 10 | 3 | 21,616 | 0.046 | +0.0059 |
| C1 | 48 | 0 | 0.0% | 27 | 7 | — | 0.000 | +0.0105 |
| C2 | 48 | 0 | 0.0% | 27 | 7 | — | 0.000 | +0.0105 |
| C3 | 48 | 0 | 0.0% | 27 | 7 | — | 0.000 | +0.0105 |
| D3 | 48 | 2 | 4.2% | 21 | 9 | 14,935 | 0.067 | +0.0061 |
| G0 | 48 | 0 | 0.0% | 27 | 7 | — | 0.000 | +0.0105 |

## thr

| Arm | n | Discoveries | Rate | Submitted | False promotions | Research evals / discovery | Discoveries / 1,000 evals | Mean hidden gain |
|---|---|---|---|---|---|---|---|---|
| B3 | 32 | 2 | 6.2% | 5 | 1 | 14,351 | 0.070 | +0.0249 |
| C1 | 32 | 5 | 15.6% | 20 | 8 | 6,861 | 0.146 | +0.0335 |
| C2 | 32 | 5 | 15.6% | 20 | 8 | 6,861 | 0.146 | +0.0335 |
| C3 | 32 | 5 | 15.6% | 20 | 8 | 6,861 | 0.146 | +0.0335 |
| D3 | 32 | 5 | 15.6% | 14 | 3 | 3,738 | 0.267 | +0.0302 |
| G0 | 32 | 5 | 15.6% | 20 | 8 | 6,861 | 0.146 | +0.0335 |

Transfer (H8) and later-generation-vs-parent on unseen families (H3a, H3b): see `E150_META_IMPROVEMENT_REPORT.md`.
