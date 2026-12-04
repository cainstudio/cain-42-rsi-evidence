# E378-A — Final report: The Source-Diversity Effect Size

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: SOURCE_DIVERSITY_EFFECT_SIZE_SUPPORTED.** A preregistered meta-analysis of the three sealed
source-diversity experiments — 192 paired rows, **0 new experimental worlds, 0 model calls**.
The pairing is `y_majority - y_correlated` per salt/panel/index:
E373A share 0 − share 25; E374A/E376A ABC − A_ONLY.

## Pooled result

| quantity | value |
|---|---|
| pairs | 192 |
| majority correct | 163/192 = **0.849** (Wilson 0.791–0.893) |
| correlated single correct | 46/192 = **0.240** (Wilson 0.185–0.305) |
| paired risk difference | **+0.609** (bootstrap 95% CI +0.536–+0.677) |
| heterogeneity | Q 2.307, I² 13.32% |

## Per study

| study | pairs | majority rate | correlated rate | paired d |
|---|---|---|---|---|
| E373A | 48 | 0.854 | 0.146 | +0.708 |
| E374A | 48 | 0.854 | 0.125 | +0.729 |
| E376A | 96 | 0.844 | 0.344 | +0.500 |

## Hypotheses

| Hypothesis | Verdict | Detail |
|---|---|---|
| H1_pooled_majority_rate | **SUPPORTED** | pooled majority rate >=0.70 and Wilson lower >0.60 |
| H2_pooled_correlated_rate | **SUPPORTED** | pooled correlated-single rate <=0.35 and Wilson upper <0.50 |
| H3_pooled_effect | **SUPPORTED** | pooled paired difference >=0.40 and bootstrap 95% CI excludes 0 |
| H4_effect_in_every_study | **SUPPORTED** | every study has a paired mean difference >0.20 |
| H5_strong_effect | **SUPPORTED** | the bootstrap 95% CI lower bound exceeds 0.40 |
| H6_synthesis_only | **SUPPORTED** | 0 new experimental worlds and 0 model calls; the effect is re-derived from sealed raw rows |
| H7_external_review | **BLOCKED** | external review NOT OBTAINED |

## The finding

**The source-diversity effect is large and robust.** A majority that includes clean sources is
correct **84.9%** of the time versus **24.0%** for a correlated single
source; the pooled paired gain is **+0.609** with a confidence interval that excludes both
zero and 0.40. The effect is positive in every study (d = +0.708,
+0.729, +0.500) and the heterogeneity
is low (I² 13.3%).

This is why the earlier fixed-gate verdicts (E373-A, E374-A, E376-A) were **NOT_SUPPORTED** while the
mechanism was real: a one-episode miss on a single arm is not evidence against a +0.61 effect. The
meta-analysis reports the effect with its uncertainty; it does not relabel those sealed verdicts.

## What this does not show

This is a synthesis of three constructed experiments from the same project, not a new experimental
result. The three studies share a world family and a designed data coalition, not a model; the pairing
is by salt/panel/index; the bootstrap is over observed pairs; there is no external reviewer. Rows are a
design cost, not money or latency. One host, 0 model calls, engine source withheld, external reviewer
**NOT OBTAINED**.
