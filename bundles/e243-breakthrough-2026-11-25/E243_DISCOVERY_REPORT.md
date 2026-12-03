# E243 — Scientific Discovery Beyond the E240 Ceiling (Track C, Gate G08)

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict (`H04_noisy_discovery_beyond_ceiling`):** **SUPPORTED**  
Environment: 256 laws, 96 conditions (64 confounded), **12% observation noise**, **15% misspecified out-of-class laws**, budget=24 queries (Shannon channel capacity = 0.471 bits/query → 11.3 bits capacity for 8-bit law space), Independent Adversarial Falsifier on last 2 queries.

- vs Random: 82/90 vs 33/90 (+52/-3, Δ=+0.544, 95% CI [+0.422, +0.656], p=7.71e-13) · Holm p = `1.3e-11`
- vs E240 Deterministic Elimination: 82/90 vs 30/90 (+54/-2, Δ=+0.578, 95% CI [+0.467, +0.678], p=2.22e-14) · Holm p = `0.0`
- vs Uncertainty Sampling: 82/90 vs 67/90 (+22/-7, Δ=+0.167, 95% CI [+0.067, +0.278], p=4.07e-03) · Holm p = `0.024390175939`
- Misspecified laws recovered per salt: `['4/4', '4/4', '3/4']` · Falsifier corrections: `[2, 3, 2]`

| Policy | Exact Law Recovery (Pooled) | False Discoveries (Confident Wrong) | Mean Info Gain |
|---|---|---|---|
| `exact_eig_noisy` | **82/90** | 2 | 7.536 bits |
| `approx_eig` | **68/90** | 6 | 7.201 bits |
| `uncertainty_sampling` | **67/90** | 17 | 7.357 bits |
| `budget_matched_search` | **40/90** | 8 | 5.558 bits |
| `sequential` | **51/90** | 13 | 5.944 bits |
| `random` | **33/90** | 6 | 4.7 bits |
| `e240_deterministic` | **30/90** | 60 | 0.0 bits |
