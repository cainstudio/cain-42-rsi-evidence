# KSR-25M — Long-Horizon Latent-Subgoal RSI Under a Bounded Shared Memory

**FIRME AI CORPORATION · AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Verdict:** `UTILITY_RETENTION_PARTIAL` · planned MDE80 **0.0318** at n = 153 paired worlds (2 salts × 64).

## Headline

Retention policy matters, but not as much as we hoped: utility-aware eviction beats evicting the oldest (+0.0977) and random eviction (+0.1162) at the same capacity and budget, and restores primary capability (+0.1085). It does NOT beat simply stopping when the memory is full (+0.0452, below the 0.05 SESOI). Eviction can avoid damage; it does not create capability. Stopping remains the strongest policy; if you must evict, evict what the current tasks cannot use.

## Arms (six generations, exact 960/1920 charge)

| Arm | depth-3 | primary | library | bridges | evicted | gen 1/2/3/4/5/6 depth-3 |
|---|---|---|---|---|---|---|
| `FROZEN6` | 0.0984 | 0.2015 | 31.5 | 0.0 | 0.0 | 0.011/0.019/0.038/0.059/0.078/0.098 |
| `FROZEN6_2X` | 0.1746 | 0.2700 | 31.4 | 0.0 | 0.0 | 0.010/0.027/0.056/0.093/0.142/0.175 |
| `SG6` | 0.3611 | 0.3973 | 32.0 | 21.7 | 0.0 | 0.092/0.237/0.361/0.361/0.361/0.361 |
| `EVICT_OLDEST` | 0.3086 | 0.3491 | 32.0 | 48.0 | 26.2 | 0.092/0.240/0.332/0.295/0.289/0.309 |
| `EVICT_RANDOM` | 0.2900 | 0.3285 | 32.0 | 48.0 | 26.2 | 0.088/0.236/0.332/0.293/0.293/0.290 |
| `EVICT_UTILITY` | 0.4062 | 0.4576 | 32.0 | 48.0 | 26.2 | 0.091/0.231/0.367/0.381/0.379/0.406 |

## Hypotheses

| ID | Hypothesis | Δ | 95% CI | MDE80 | Verdict |
|---|---|---|---|---|---|
| `H01` | UTILITY_RETENTION_BEATS_OLDEST | +0.0977 | [+0.0689, +0.1264] | 0.0407 | **CONFIRMED_DECISION_GRADE** |
| `H02` | UTILITY_RETENTION_BEATS_RANDOM | +0.1162 | [+0.0857, +0.1467] | 0.0431 | **CONFIRMED_DECISION_GRADE** |
| `H03` | UTILITY_RETENTION_BEATS_STOPPING | +0.0452 | [+0.0108, +0.0795] | 0.0487 | **SIGNIFICANT_BELOW_SESOI** |
| `H04` | UTILITY_RETENTION_BEATS_FROZEN | +0.3079 | [+0.2782, +0.3375] | 0.0420 | **CONFIRMED_DECISION_GRADE** |
| `H05` | UTILITY_RETENTION_BEATS_2X_COMPUTE | +0.2317 | [+0.1969, +0.2664] | 0.0492 | **CONFIRMED_DECISION_GRADE** |
| `H06` | UTILITY_RESTORES_PRIMARY_VERSUS_OLDEST | +0.1085 | [+0.0918, +0.1253] | 0.0237 | **CONFIRMED_UNDERPOWERED** |
| `H07` | UTILITY_CURVE_GROWS_GEN3_TO_GEN6 | +0.0393 | [+0.0042, +0.0744] | 0.0497 | **CONFIRMED_UNDERPOWERED** |

## Why it matters

KSR-25 broke the depth-3 cap with latent subgoals at three generations. KSR-25M asks what a long-horizon
mission does when the shared memory is full. The answer is measured, not assumed: **the gain persists at
its generation-3 value and does not compound further**, because the 32-entry library is full. Evicting to
admit more bridges does not help (H01) and costs overall capability (H06). The next lever is retention
policy (what to keep), not more generations.

## Limits

- constructed permutation substrate; deterministic agents, not LLM agents
- the cap (32), reserve (8), eviction rule (oldest admitted bridge) and world are operator-declared
- two salts x 64 worlds on one host; no external reviewer; no third-party audit
- consolidation is one eviction policy; smarter retention (credit, recomputation) is not tested
- the depth-3 endpoint saturates at 0.3447 for SG6 by generation 3; more generations cannot exceed the library
