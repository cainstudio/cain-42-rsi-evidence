# E192 — Can the organism recover when its domain changes?

FIRME AI CORPORATION · CAIN-42 is an AGI–RSI research organism. · **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict: RECOVERY_SUPPORTED** (preregistered; needs H1 and H2 on both salts)

## Salt main (48 domains)

- adapt_vs_scratchx: +0.175 (95% CI +0.147..+0.203)
- adapt_vs_frozen: +0.056 (95% CI +0.043..+0.069)
- adapt_vs_scratchx_drift6: -0.035 (95% CI -0.046..-0.024)
- prune_vs_adapt: -0.036 (95% CI -0.043..-0.028)
- H1 SUPPORTED, H2 SUPPORTED, H3 NOT SUPPORTED, H4 NOT SUPPORTED
- source-phase search per domain (extra cost of adapt, not matched): 129846 candidates

| cell | g0 | frozen | adapt | prune | scratch | scratchx | adapt - scratchx | search adapt / scratchx |
|---|---|---|---|---|---|---|---|---|
| drift1_k2 | 0.225 | 0.574 | 0.581 | 0.492 | 0.231 | 0.256 | +0.324 (95% CI +0.279..+0.369) | 26545 / 37520 |
| drift1_k4 | 0.225 | 0.574 | 0.625 | 0.594 | 0.308 | 0.358 | +0.267 (95% CI +0.217..+0.316) | 79338 / 92857 |
| drift3_k2 | 0.222 | 0.278 | 0.303 | 0.254 | 0.226 | 0.251 | +0.052 (95% CI +0.033..+0.071) | 38805 / 36822 |
| drift3_k4 | 0.222 | 0.278 | 0.421 | 0.380 | 0.320 | 0.365 | +0.056 (95% CI +0.023..+0.089) | 131250 / 97203 |
| drift6_k2 | 0.220 | 0.224 | 0.233 | 0.231 | 0.229 | 0.260 | -0.027 (95% CI -0.039..-0.015) | 38157 / 37363 |
| drift6_k4 | 0.220 | 0.224 | 0.331 | 0.330 | 0.324 | 0.374 | -0.043 (95% CI -0.060..-0.026) | 135484 / 97668 |

## Salt rep (48 domains)

- adapt_vs_scratchx: +0.182 (95% CI +0.153..+0.211)
- adapt_vs_frozen: +0.075 (95% CI +0.058..+0.092)
- adapt_vs_scratchx_drift6: -0.035 (95% CI -0.048..-0.023)
- prune_vs_adapt: -0.038 (95% CI -0.046..-0.029)
- H1 SUPPORTED, H2 SUPPORTED, H3 NOT SUPPORTED, H4 NOT SUPPORTED
- source-phase search per domain (extra cost of adapt, not matched): 129593 candidates

| cell | g0 | frozen | adapt | prune | scratch | scratchx | adapt - scratchx | search adapt / scratchx |
|---|---|---|---|---|---|---|---|---|
| drift1_k2 | 0.219 | 0.556 | 0.572 | 0.469 | 0.231 | 0.252 | +0.319 (95% CI +0.273..+0.366) | 27905 / 37562 |
| drift1_k4 | 0.219 | 0.556 | 0.660 | 0.632 | 0.318 | 0.379 | +0.281 (95% CI +0.226..+0.336) | 91432 / 95842 |
| drift3_k2 | 0.215 | 0.277 | 0.308 | 0.255 | 0.223 | 0.242 | +0.067 (95% CI +0.046..+0.088) | 39136 / 39654 |
| drift3_k4 | 0.215 | 0.277 | 0.424 | 0.387 | 0.311 | 0.365 | +0.060 (95% CI +0.020..+0.100) | 132213 / 94630 |
| drift6_k2 | 0.227 | 0.228 | 0.231 | 0.230 | 0.230 | 0.247 | -0.016 (95% CI -0.023..-0.009) | 38002 / 41189 |
| drift6_k4 | 0.227 | 0.228 | 0.310 | 0.308 | 0.310 | 0.364 | -0.054 (95% CI -0.074..-0.034) | 131322 / 99320 |

## Limits

- Concepts and the composition structure are shared by design when drift is 1 or 3 of 6, so an advantage for prior knowledge there is partly built in; drift 6 is the case without shared concepts.
- scratchx was allowed at least adapt's search but can stop earlier; the spent search is in the table.
- Constructed integer-tuple domain; designed learner; no model; $0; one host; same team; external review NOT COMPLETED.
