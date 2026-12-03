# E174 — Self-improvement on harder real benchmarks (2024/2025 competition maths, APPS competition programming)

FIRME AI CORPORATION · CAIN-42 · **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

Model claude-haiku-5-5; at most 2 model calls per problem; 1226 model calls, $0.68 of a $2.00 ceiling. Frozen commit `17b6c3a5f`.
Lesson applied from E173: the coding process is selected on hard APPS development problems (not saturated HumanEval).

## What the organism selected (development problems only)

- Maths (dev: 40 AIME 1983-2023): `{"style": "direct", "tool": "none", "second": "none"}` → `{"second": "verify", "style": "direct", "tool": "python"}`
- Software (dev: 30 APPS competition): `{"plan": "direct", "second": "none"}` → `{"plan": "direct", "second": "doctest_repair"}`

## Confirmatory results (sealed)

- **H1 — 183 sealed 2024/2025 competition problems (HMMT Feb 2024/2025, CMIMC, SMT, BRUMO):** 0.295 vs 0.071, difference +0.2240 (95% CI +0.1563..+0.2918; n=183; p=4.2e-10; won 45 / lost 4, exact McNemar p=4.1e-10) → **SUPPORTED**
- **H2 — 60 sealed APPS competition-level programs:** 0.833 vs 0.700, difference +0.1333 (95% CI +0.0466..+0.2201; n=60; p=0.0019; won 8 / lost 0, exact McNemar p=0.0039) → **SUPPORTED**
- **H3 — vs a random other process:** maths 0.295 vs 0.071, difference +0.2240 (95% CI +0.1563..+0.2918; n=183; p=4.2e-10; won 45 / lost 4, exact McNemar p=4.1e-10) → **SUPPORTED**; software 0.833 vs 0.700, difference +0.1333 (95% CI +0.0466..+0.2201; n=60; p=0.0019; won 8 / lost 0, exact McNemar p=0.0039) → **SUPPORTED**
- **H4 — maths replication (100 further AIME):** 0.650 vs 0.270, difference +0.3800 (95% CI +0.2844..+0.4756; n=100; p=3.4e-12; won 38 / lost 0, exact McNemar p=3.6e-12) → **SUPPORTED**
- Disclosure: the preregistered random control (seed 174, drawn among processes other than theta*) drew the original process for maths, so H3_math repeats H1 and is not an independent test of selection versus luck.

## Accuracy per competition (sealed, descriptive)

- BRUMO 2025 · theta0: 23.3%
- BRUMO 2025 · theta_random: 23.3%
- BRUMO 2025 · theta_star: 50.0%
- CMIMC 2025 · theta0: 0.0%
- CMIMC 2025 · theta_random: 0.0%
- CMIMC 2025 · theta_star: 20.0%
- HMMT Feb 2024 · theta0: 3.3%
- HMMT Feb 2024 · theta_random: 3.3%
- HMMT Feb 2024 · theta_star: 23.3%
- HMMT Feb 2025 · theta0: 3.3%
- HMMT Feb 2025 · theta_random: 3.3%
- HMMT Feb 2025 · theta_star: 26.7%
- SMT 2025 · theta0: 7.5%
- SMT 2025 · theta_random: 7.5%
- SMT 2025 · theta_star: 30.2%

## Limits

- Public problems (may be in training data); symbolic answers scored by a light normaliser equally for every process; designed strategies selected, not invented; one model; same team; no external review. AGI NOT ESTABLISHED · RSI EXPERIMENTAL.
