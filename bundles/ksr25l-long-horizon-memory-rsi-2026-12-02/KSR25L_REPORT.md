# KSR-25L — Long-Horizon Latent-Subgoal RSI Under a Bounded Shared Memory

**FIRME AI CORPORATION · AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

**Verdict:** `LONG_HORIZON_PERSISTENCE_PARTIAL` · planned MDE80 **0.0318** at n = 128 paired worlds (2 salts × 64).

## Headline

The latent-subgoal gain survives six generations but stops compounding at generation 3, when the shared memory (32 entries) fills. Consolidation churns the library without raising the ceiling (H01 -0.0532, INFORMATIVE_NULL) and costs primary capability (H06 -0.0612, NOT_CONFIRMED). Capacity, not generation count, is the binding constraint.

## Arms (six generations, exact 960/1920 charge)

| Arm | depth-3 | primary | library | bridges | evicted | gen 1/2/3/4/5/6 depth-3 |
|---|---|---|---|---|---|---|
| `FROZEN6` | 0.0825 | 0.1948 | 31.4 | 0.0 | 0.0 | 0.008/0.021/0.033/0.047/0.063/0.083 |
| `FROZEN6_2X` | 0.1345 | 0.2476 | 31.4 | 0.0 | 0.0 | 0.009/0.024/0.043/0.073/0.103/0.135 |
| `SG6` | 0.3447 | 0.3951 | 32.0 | 21.7 | 0.0 | 0.083/0.221/0.345/0.345/0.345/0.345 |
| `CONSOLIDATE` | 0.2915 | 0.3340 | 32.0 | 48.0 | 26.1 | 0.084/0.224/0.320/0.293/0.294/0.292 |
| `CONSOLIDATE_RANDOM` | 0.0166 | 0.0776 | 32.0 | 48.0 | 26.3 | 0.010/0.017/0.018/0.019/0.017/0.017 |

## Hypotheses

| ID | Hypothesis | Δ | 95% CI | MDE80 | Verdict |
|---|---|---|---|---|---|
| `H01` | CONSOLIDATION_BEATS_NO_CONSOLIDATION | -0.0532 | [-0.0863, -0.0202] | 0.0468 | **INFORMATIVE_NULL** |
| `H02` | CONSOLIDATION_BEATS_FROZEN_AT_6_GENERATIONS | +0.2090 | [+0.1838, +0.2342] | 0.0357 | **CONFIRMED_DECISION_GRADE** |
| `H03` | SUBGOAL_GAIN_SURVIVES_SIX_GENERATIONS | +0.2622 | [+0.2367, +0.2878] | 0.0362 | **CONFIRMED_DECISION_GRADE** |
| `H04` | CONSOLIDATION_BEATS_RANDOM_BRIDGES | +0.2749 | [+0.2517, +0.2981] | 0.0328 | **CONFIRMED_DECISION_GRADE** |
| `H05` | CONSOLIDATION_BEATS_2X_COMPUTE | +0.1570 | [+0.1284, +0.1856] | 0.0405 | **CONFIRMED_DECISION_GRADE** |
| `H06` | CONSOLIDATION_HARMS_PRIMARY_AT_MOST_0.02 | -0.0612 | [-0.0828, -0.0395] | 0.0307 | **NOT_CONFIRMED** |
| `H07` | CURVE_GROWS_FROM_GEN3_TO_GEN6 | -0.0283 | [-0.0617, +0.0051] | 0.0473 | **UNDERPOWERED** |

## Why it matters

KSR-25 broke the depth-3 cap with latent subgoals at three generations. KSR-25L asks what a long-horizon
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
