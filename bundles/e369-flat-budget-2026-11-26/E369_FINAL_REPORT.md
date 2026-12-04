# E369 — final report

**FLAT_BUDGET_TIMING_LAW_SUPPORTED** · AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL

Generated 2026-11-26T15:06:02Z at `e7a6ed4e4f74f6f7ce90af567401a6f497796186`. 24 sealed instances (2 fresh salts x 2 grammars x 6 worlds), 24/24 class-sound certificates, 8 development worlds.

## The law

For a timing adversary, a time-invariant schedule with period K that covers every non-certificate row once per period has a bound of exactly K rounds, independent of how the K rounds are distributed. A budget that varies over time has a bound set by its slowest period (and the transition across a period boundary), not by its average. At an equal long-run cost, the flat schedule minimises the worst-case bound: spending the budget evenly is the only lever.

## Result

| quantity | primary | replication | all |
|---|---|---|---|
| mean_m | 6.0 | 6.416666666666667 | 6.208333333333333 |
| mean_R | 250.0 | 249.58333333333334 | 249.79166666666666 |
| mean_K0 | 8.0 | 8.0 | 8.0 |
| class_sound | 12 | 12 | 24 |
| flat_exact | 12 | 12 | 24 |
| burst_exact | 12 | 12 | 24 |
| adapt_double | 12 | 12 | 24 |
| adapt_not_better | 12 | 12 | 24 |
| random_worse | 12 | 12 | 24 |

| schedule | bound | mean latency | rows/round |
|---|---|---|---|
| FLAT | 8.000 | 4.281 | 31.224 |
| BURST_SAME_K | 8.000 | 4.269 | 31.224 |
| ADAPT_2X | 16.000 | 5.521 | 31.224 |
| RANDOM_K | 16.000 | 5.685 | 33.663 |
| FULL | 1.000 | 1.000 | 249.792 |

## Hypotheses

| hypothesis | verdict | detail |
|---|---|---|
| H1_flat_bound_is_the_period | SUPPORTED | the flat schedule's timing bound is exactly K0 = ceil(R/B) in 12/12 instances |
| H2_adaptive_doubles_the_bound | SUPPORTED | the two-level adaptive budget's bound is at least 1.8x K0 in 12/12 instances |
| H3_adaptive_never_beats_flat_at_equal_cost | SUPPORTED | the adaptive bound is at least the flat bound at its own measured average cost in 12/12 instances |
| H4_random_periods_are_worse | SUPPORTED | randomising the period fast/slow gives a realised bound at least 1.5x K0 in 12/12 instances |
| H5_distribution_invariance | SUPPORTED | at the same period K0, alternating 0-row and 2B-row rounds has the same bound exactly K0 in 12/12 instances |
| H8_dev_selection | SUPPORTED | development-only selection chose FLAT; on the sealed set it matches or beats the adaptive/random bounds in 12/12 at no more than 1.10x their cost in 12/12 |
| H6_replication | SUPPORTED | the replication salt repeats H1-H5 and H8: H1_flat_bound_is_the_period=SUPPORTED; H2_adaptive_doubles_the_bound=SUPPORTED; H3_adaptive_never_beats_flat_at_equal_cost=SUPPORTED; H4_random_periods_are_worse=SUPPORTED; H5_distribution_invariance=SUPPORTED; H8_dev_selection=SUPPORTED |
| H7_external_review | BLOCKED | no external reviewer; no third-party audit |

## Development-only selection

Selected: **FLAT**. Rule: min mean timing bound among arms at <= 1.10x the nominal per-round budget; tie -> min cost; tie -> arm order.

| arm | mean bound (dev) | mean cost (dev) |
|---|---|---|
| FLAT | 8.000 | 31.250 |
| BURST_SAME_K | 8.000 | 31.250 |
| ADAPT_2X | 16.000 | 31.250 |
| RANDOM_K | 16.000 | 39.081 |

## Replication

Replication verdict: **SUPPORTED**.
- H1_flat_bound_is_the_period: **SUPPORTED** — the flat schedule's timing bound is exactly K0 = ceil(R/B) in 12/12 instances
- H2_adaptive_doubles_the_bound: **SUPPORTED** — the two-level adaptive budget's bound is at least 1.8x K0 in 12/12 instances
- H3_adaptive_never_beats_flat_at_equal_cost: **SUPPORTED** — the adaptive bound is at least the flat bound at its own measured average cost in 12/12 instances
- H4_random_periods_are_worse: **SUPPORTED** — randomising the period fast/slow gives a realised bound at least 1.5x K0 in 12/12 instances
- H5_distribution_invariance: **SUPPORTED** — at the same period K0, alternating 0-row and 2B-row rounds has the same bound exactly K0 in 12/12 instances
- H8_dev_selection: **SUPPORTED** — development-only selection chose FLAT; on the sealed set it matches or beats the adaptive/random bounds in 12/12 at no more than 1.10x their cost in 12/12

## D1 — the v1 reporting run (preserved)

v1 verdict: **FLAT_BUDGET_TIMING_LAW_SUPPORTED**. v1 completed; the only change was a reporting field (`round_sizes`) so the verifier can recompute the measured average cost. v2 re-ran with fresh salts and has **identical bounds** ({'FLAT': 8.0, 'BURST_SAME_K': 8.0, 'ADAPT_2X': 16.0, 'RANDOM_K': 16.0, 'FULL': 1.0}). v1 rows are in `E369_RUN_REPORT.v1.json` unchanged.

## Per-instance

| instance | m | R | K0 | FLAT | BURST | ADAPT | RANDOM |
|---|---|---|---|---|---|---|---|
| primary/T2_K2/w0 | 5 | 251 | 8 | 8 | 8 | 16 | 16 |
| primary/T2_K2/w1 | 5 | 251 | 8 | 8 | 8 | 16 | 16 |
| primary/T2_K2/w2 | 5 | 251 | 8 | 8 | 8 | 16 | 16 |
| primary/T2_K2/w3 | 5 | 251 | 8 | 8 | 8 | 16 | 16 |
| primary/T2_K2/w4 | 5 | 251 | 8 | 8 | 8 | 16 | 16 |
| primary/T2_K2/w5 | 5 | 251 | 8 | 8 | 8 | 16 | 16 |
| primary/T3_K3/w0 | 7 | 249 | 8 | 8 | 8 | 16 | 16 |
| primary/T3_K3/w1 | 7 | 249 | 8 | 8 | 8 | 16 | 16 |
| primary/T3_K3/w2 | 7 | 249 | 8 | 8 | 8 | 16 | 16 |
| primary/T3_K3/w3 | 7 | 249 | 8 | 8 | 8 | 16 | 16 |
| primary/T3_K3/w4 | 7 | 249 | 8 | 8 | 8 | 16 | 16 |
| primary/T3_K3/w5 | 7 | 249 | 8 | 8 | 8 | 16 | 16 |
| replication/T2_K2/w0 | 5 | 251 | 8 | 8 | 8 | 16 | 16 |
| replication/T2_K2/w1 | 5 | 251 | 8 | 8 | 8 | 16 | 16 |
| replication/T2_K2/w2 | 6 | 250 | 8 | 8 | 8 | 16 | 16 |
| replication/T2_K2/w3 | 5 | 251 | 8 | 8 | 8 | 16 | 16 |
| replication/T2_K2/w4 | 5 | 251 | 8 | 8 | 8 | 16 | 16 |
| replication/T2_K2/w5 | 5 | 251 | 8 | 8 | 8 | 16 | 16 |
| replication/T3_K3/w0 | 7 | 249 | 8 | 8 | 8 | 16 | 16 |
| replication/T3_K3/w1 | 7 | 249 | 8 | 8 | 8 | 16 | 16 |
| replication/T3_K3/w2 | 11 | 245 | 8 | 8 | 8 | 16 | 16 |
| replication/T3_K3/w3 | 7 | 249 | 8 | 8 | 8 | 16 | 16 |
| replication/T3_K3/w4 | 7 | 249 | 8 | 8 | 8 | 16 | 16 |
| replication/T3_K3/w5 | 7 | 249 | 8 | 8 | 8 | 16 | 16 |

## Limits

- constructed exact-length DNF worlds; the certificate is the E364/E306 best-of-5 greedy hitting set
- drift is a one-row out-of-class change; truth-preserving rewrites are not drift
- the timing adversary chooses the injection round and row with the realised schedule in view
- latency is counted in verification rounds; wall-clock latency, money and query rate are unpriced
- the two-level policy is a fixed 2:1 duty (an alarm-driven policy is equivalent in the adversary's view: it can wait for the slow phase)
- the dev-only selection is a bounded choice over four designed schedules, not a compounding or general-intelligence claim
- one host; 0 model calls; $0 API; 0 weights trained
- engine source withheld from the public bundle; the standalone verifier recomputes every gap, bound, hypothesis and verdict
- external reviewer NOT OBTAINED; no third-party audit; not general intelligence
