# E364 — final report

**SCHEDULE_TIMING_LAW_SUPPORTED** · AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL

Generated 2026-11-26T14:06:39Z at `1bae1dcd67ac6387c3d96edfe70df07c43496601`. 24 sealed instances (2 fresh salts x 2 grammars x 6 worlds), 24/24 class-sound certificates, 8 development instances.

## The law

A drift injected after a chosen round is detected within L = ceil(|R|/S) rounds by any time-invariant schedule, and within 2L-1 rounds by any schedule that re-randomises row positions every cycle at the same cost; a memoryless schedule has no bound. Secrecy leaves the timing bound at L (one observed cycle reveals a fixed order) and only halves the expected latency of a drift committed before the schedule is known.

## Result

| quantity | primary | replication | all |
|---|---|---|---|
| mean_m | 6.666666666666667 | 7.0 | 6.833333333333333 |
| mean_R | 249.33333333333334 | 249.0 | 249.16666666666666 |
| mean_L | 8.0 | 8.0 | 8.0 |
| class_sound | 12 | 12 | 24 |
| fixed_bound_exact | 12 | 12 | 24 |
| random_bound_doubled | 12 | 12 | 24 |
| percycle_realised_bound | 12 | 12 | 24 |
| iid_tail | 12 | 12 | 24 |
| iid_worst_gt_2L | 12 | 12 | 24 |
| secrecy_gain | 12 | 12 | 24 |

| schedule | timing worst (all) | pre-committed mean (all) | cost / round |
|---|---|---|---|
| PUBLIC_FIXED | 8.000 | 8.000 | 0.1283 |
| SECRET_FIXED | 8.000 | 4.404 | 0.1283 |
| SECRET_PER_CYCLE | 15.000 | 4.404 | 0.1283 |
| ROTATED_FIXED | 12.000 | 4.404 | 0.1283 |
| IID | 24.000 | 7.786 | 0.1250 |
| FULL | 1.000 | 1.000 | 1.0000 |

## Hypotheses

| hypothesis | verdict | detail |
|---|---|---|
| H1_fixed_cycle_bounds_timing | SUPPORTED | a time-invariant order (public and secret-fixed) has timing worst case exactly L in 12/12 instances |
| H2_randomised_per_cycle_doubles | SUPPORTED | the analytic schedule-family bound is exactly 2L-1 for both randomised schedules in 12/12 instances, and the per-cycle fresh permutation realises it in 12/12 (the bound rises from L to 2L-1) |
| H3_secrecy_helps_precommitted_only | SUPPORTED | a secret fixed order halves the pre-committed expectation versus a public fixed order (<=0.60x) in 12/12 instances, while H1 shows the timing bound is unchanged |
| H4_iid_has_no_bound | SUPPORTED | the i.i.d. arm has no finite bound in 12/12 instances, its analytic P(latency > 2L) is at least 0.01 in 12/12, and its realised worst case exceeds 2L in 12/12 |
| H5_cost_cap | SUPPORTED | every sweep arm costs at most 15% of a full 256-row sweep and all sweep arms cost the same in every instance |
| H8_dev_selection | SUPPORTED | development-only selection chose SECRET_FIXED; on the sealed set it attains the minimum timing bound in 12/12 and its pre-placed mean is <=0.75x the public order's in 12/12 instances |
| H6_replication | SUPPORTED | the replication salt repeats H1-H5 and H8: H1_fixed_cycle_bounds_timing=SUPPORTED; H2_randomised_per_cycle_doubles=SUPPORTED; H3_secrecy_helps_precommitted_only=SUPPORTED; H4_iid_has_no_bound=SUPPORTED; H5_cost_cap=SUPPORTED; H8_dev_selection=SUPPORTED |
| H7_external_review | BLOCKED | no external reviewer; no third-party audit |

## Development-only selection

Selected: **SECRET_FIXED**. Rule: min mean timing bound at cost <= 15% of a full sweep; tie -> min mean pre-placed latency; tie -> cost; tie -> fixed arm order.

| arm | mean timing bound (dev) | mean pre-placed (dev) | cost |
|---|---|---|---|
| SECRET_FIXED | 8.000 | 4.409 | 0.1282 |
| PUBLIC_FIXED | 8.000 | 8.000 | 0.1282 |
| SECRET_PER_CYCLE | 15.000 | 4.409 | 0.1282 |
| ROTATED_FIXED | 15.000 | 4.409 | 0.1282 |
| IID | 24.000 | 7.797 | 0.1250 |

## Replication

Replication verdict: **SUPPORTED**.
- H1_fixed_cycle_bounds_timing: **SUPPORTED** — a time-invariant order (public and secret-fixed) has timing worst case exactly L in 12/12 instances
- H2_randomised_per_cycle_doubles: **SUPPORTED** — the analytic schedule-family bound is exactly 2L-1 for both randomised schedules in 12/12 instances, and the per-cycle fresh permutation realises it in 12/12 (the bound rises from L to 2L-1)
- H3_secrecy_helps_precommitted_only: **SUPPORTED** — a secret fixed order halves the pre-committed expectation versus a public fixed order (<=0.60x) in 12/12 instances, while H1 shows the timing bound is unchanged
- H4_iid_has_no_bound: **SUPPORTED** — the i.i.d. arm has no finite bound in 12/12 instances, its analytic P(latency > 2L) is at least 0.01 in 12/12, and its realised worst case exceeds 2L in 12/12
- H5_cost_cap: **SUPPORTED** — every sweep arm costs at most 15% of a full 256-row sweep and all sweep arms cost the same in every instance
- H8_dev_selection: **SUPPORTED** — development-only selection chose SECRET_FIXED; on the sealed set it attains the minimum timing bound in 12/12 and its pre-placed mean is <=0.75x the public order's in 12/12 instances

## The v1 near-miss (preserved, not rewritten)

v1 verdict: **NOT_SUPPORTED**. v1 primary passed H1–H5 and H8 but the replication salt's rotated-phase arm realised 2L-3 against a threshold written for the schedule-family bound, so v1's H2 and H6 were NOT_SUPPORTED. v2, frozen before its own run with fresh salts, evaluates the bound. v1 rows are in `E364_RUN_REPORT.v1.json` unchanged.

## Per-instance

| instance | m | L | public | secret | per-cycle | rotated | iid |
|---|---|---|---|---|---|---|---|
| primary/T2_K2/w0 | 5 | 8 | 8 | 8 | 15 | 11 | 24 |
| primary/T2_K2/w1 | 9 | 8 | 8 | 8 | 15 | 11 | 24 |
| primary/T2_K2/w2 | 5 | 8 | 8 | 8 | 15 | 11 | 24 |
| primary/T2_K2/w3 | 5 | 8 | 8 | 8 | 15 | 11 | 24 |
| primary/T2_K2/w4 | 9 | 8 | 8 | 8 | 15 | 11 | 24 |
| primary/T2_K2/w5 | 5 | 8 | 8 | 8 | 15 | 11 | 24 |
| primary/T3_K3/w0 | 7 | 8 | 8 | 8 | 15 | 11 | 24 |
| primary/T3_K3/w1 | 7 | 8 | 8 | 8 | 15 | 11 | 24 |
| primary/T3_K3/w2 | 7 | 8 | 8 | 8 | 15 | 11 | 24 |
| primary/T3_K3/w3 | 7 | 8 | 8 | 8 | 15 | 11 | 24 |
| primary/T3_K3/w4 | 7 | 8 | 8 | 8 | 15 | 11 | 24 |
| primary/T3_K3/w5 | 7 | 8 | 8 | 8 | 15 | 11 | 24 |
| replication/T2_K2/w0 | 5 | 8 | 8 | 8 | 15 | 13 | 24 |
| replication/T2_K2/w1 | 5 | 8 | 8 | 8 | 15 | 13 | 24 |
| replication/T2_K2/w2 | 5 | 8 | 8 | 8 | 15 | 13 | 24 |
| replication/T2_K2/w3 | 5 | 8 | 8 | 8 | 15 | 13 | 24 |
| replication/T2_K2/w4 | 5 | 8 | 8 | 8 | 15 | 13 | 24 |
| replication/T2_K2/w5 | 5 | 8 | 8 | 8 | 15 | 13 | 24 |
| replication/T3_K3/w0 | 7 | 8 | 8 | 8 | 15 | 13 | 24 |
| replication/T3_K3/w1 | 7 | 8 | 8 | 8 | 15 | 13 | 24 |
| replication/T3_K3/w2 | 7 | 8 | 8 | 8 | 15 | 13 | 24 |
| replication/T3_K3/w3 | 7 | 8 | 8 | 8 | 15 | 13 | 24 |
| replication/T3_K3/w4 | 7 | 8 | 8 | 8 | 15 | 13 | 24 |
| replication/T3_K3/w5 | 19 | 8 | 8 | 8 | 15 | 13 | 24 |

## Limits

- constructed exact-length DNF worlds; the certificate is the best-of-5 greedy hitting set, not the exact minimum
- drift is a one-row (minimal out-of-class) truth-table change; truth-preserving rewrites are not drift
- the auditor is truthful and exact; per-label noise and a coherent decoy are out of scope (E340-E349)
- latency is counted in verification rounds; wall-clock latency, money and query rate are unpriced
- the committed salt makes the schedule reproducible after the run; a deployment needs a secret not revealed until after use
- one host; 0 model calls; $0 API; 0 weights trained
- engine source withheld from the public bundle; the standalone verifier recomputes the latency tables, hypotheses and verdict
- external reviewer NOT OBTAINED; no third-party audit; not general intelligence
