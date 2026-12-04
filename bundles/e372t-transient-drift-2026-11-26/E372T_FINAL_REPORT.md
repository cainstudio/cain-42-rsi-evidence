# E372-T — final report

**BOUNDARY_CHECK_DOMINATES** · AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL

Generated 2026-11-26T16:01:44Z at `0af3cc26512e0dea945ca8e852f038ee668e923a`. 24 sealed instances (2 fresh salts x 2 grammars x 6 worlds), 24/24 class-sound certificates, 8 development worlds.

## The law

A sampling schedule has a per-step detection probability S/R, so a w-use transient is caught with probability at most min(1, wS/R); a per-cycle permutation samples without replacement within a cycle (bracket [1-(1-S/R)^w, min(1,wS/R)]), a per-use i.i.d. lease samples with replacement (exact 1-(1-S/R)^w). An observable schedule is strictly worse: the adversary times the window between reads and the transient is never seen. Only a check that reads the dependency the action actually uses (1 row) catches every transient, because a change can only affect an action whose input it changes.

## Result

| window | arm | caught | wrong uses | rows/use |
|---|---|---|---|---|
| W1 | SWEEP_TIMED | 0.0% | 1.00 | 32 |
| W1 | SECRET_SWEEP | 11.6% | 0.88 | 32 |
| W1 | LEASE32 | 12.4% | 0.88 | 32 |
| W1 | TARGETED | 100.0% | 0.00 | 1 |
| W1 | FULL | 100.0% | 0.00 | 256 |
| W5 | SWEEP_TIMED | 0.0% | 5.00 | 32 |
| W5 | SECRET_SWEEP | 60.3% | 3.11 | 32 |
| W5 | LEASE32 | 48.9% | 3.25 | 32 |
| W5 | TARGETED | 100.0% | 0.00 | 1 |
| W5 | FULL | 100.0% | 0.00 | 256 |
| W30 | SWEEP_TIMED | 100.0% | 7.00 | 32 |
| W30 | SECRET_SWEEP | 94.5% | 3.46 | 32 |
| W30 | LEASE32 | 88.5% | 5.95 | 32 |
| W30 | TARGETED | 100.0% | 0.00 | 1 |
| W30 | FULL | 100.0% | 0.00 | 256 |
| PERSISTENT | SWEEP_TIMED | 100.0% | 7.00 | 32 |
| PERSISTENT | SECRET_SWEEP | 94.5% | 3.46 | 32 |
| PERSISTENT | LEASE32 | 88.7% | 5.89 | 32 |
| PERSISTENT | TARGETED | 100.0% | 0.00 | 1 |
| PERSISTENT | FULL | 100.0% | 0.00 | 256 |

## Hypotheses

| hypothesis | verdict | detail |
|---|---|---|
| H1_timed_sweep_is_blind | SUPPORTED | a public sweep misses a 1-use and a 5-use transient completely (0 caught, wrong = w) in 12/12 and 12/12 instances |
| H2_persistent_is_the_control | SUPPORTED | a persistent drift is still caught within K-1 uses in 12/12 instances |
| H3_secret_sweep_without_replacement | SUPPORTED | a secret per-cycle sweep samples without replacement, so its catch rate lies in the exact bracket [1-(1-1/K)^w, min(1,w/K)] (start-averaged): W1 in 12/12, W5 in 11/12; 0<W1<1 in 12/12; W1<W5<=W30 in 12/12 |
| H4_lease_matches_sampling | SUPPORTED | a 32-row per-use lease samples with replacement, so its catch rate matches the start-averaged 1-(1-32/R)^w within 0.10 for w=1 in 12/12 and w=5 in 12/12 |
| H5_boundary_check_is_exact | SUPPORTED | reading the dependency row catches every window with 1 row/use and 0 wrong uses in 48/48 cases; the full check has 0 wrong in 48/48 |
| H8_dev_selection | SUPPORTED | development-only selection chose TARGETED; on the sealed set it has the minimum W1 wrong uses among arms within the cost cap in 12/12 and is within the cap in 12/12 |
| H6_replication | SUPPORTED | the replication salt repeats H1-H5 and H8: H1_timed_sweep_is_blind=SUPPORTED; H2_persistent_is_the_control=SUPPORTED; H3_secret_sweep_without_replacement=SUPPORTED; H4_lease_matches_sampling=SUPPORTED; H5_boundary_check_is_exact=SUPPORTED; H8_dev_selection=SUPPORTED |
| H7_external_review | BLOCKED | no external reviewer; no third-party audit |

## Development-only selection

Selected: **TARGETED**. Rule: min mean wrong uses on W1+PERSISTENT among arms at <= 15% of a full check; tie -> min cost; tie -> arm order.

| arm | mean wrong | mean cost | cost ratio |
|---|---|---|---|
| SWEEP_TIMED | 4.000 | 32.00 | 0.1250 |
| SWEEP_BLIND | 2.188 | 32.00 | 0.1250 |
| SECRET_SWEEP | 2.101 | 32.00 | 0.1250 |
| LEASE32 | 3.552 | 32.00 | 0.1250 |
| TARGETED | 0.000 | 1.00 | 0.0039 |
| FULL | 0.000 | 256.00 | 1.0000 |

## Replication

Replication verdict: **SUPPORTED**.
- H1_timed_sweep_is_blind: **SUPPORTED** — a public sweep misses a 1-use and a 5-use transient completely (0 caught, wrong = w) in 12/12 and 12/12 instances
- H2_persistent_is_the_control: **SUPPORTED** — a persistent drift is still caught within K-1 uses in 12/12 instances
- H3_secret_sweep_without_replacement: **SUPPORTED** — a secret per-cycle sweep samples without replacement, so its catch rate lies in the exact bracket [1-(1-1/K)^w, min(1,w/K)] (start-averaged): W1 in 12/12, W5 in 11/12; 0<W1<1 in 12/12; W1<W5<=W30 in 12/12
- H4_lease_matches_sampling: **SUPPORTED** — a 32-row per-use lease samples with replacement, so its catch rate matches the start-averaged 1-(1-32/R)^w within 0.10 for w=1 in 12/12 and w=5 in 11/12
- H5_boundary_check_is_exact: **SUPPORTED** — reading the dependency row catches every window with 1 row/use and 0 wrong uses in 48/48 cases; the full check has 0 wrong in 48/48
- H8_dev_selection: **SUPPORTED** — development-only selection chose TARGETED; on the sealed set it has the minimum W1 wrong uses among arms within the cost cap in 12/12 and is within the cap in 12/12

## D1 — the v1 near-miss (preserved)

v1 verdict: **NOT_SUPPORTED** — its H3 used the with-replacement formula `1-(1-1/K)^w` for a per-cycle permutation that samples **without replacement** within a cycle; the measured W5 rate (0.608) exceeded the prediction (0.487). v2 was frozen before its own run with fresh salts and tests the exact bracket plus monotonicity. v1 rows are unchanged.

## Per-instance

| instance | m | R | K | timed W1 | secret W1 | lease W1 | targeted |
|---|---|---|---|---|---|---|---|
| primary/T2_K2/w0 | 5 | 251 | 8 | 0 | 0.12 | 0.09 | 1 |
| primary/T2_K2/w1 | 5 | 251 | 8 | 0 | 0.14 | 0.11 | 1 |
| primary/T2_K2/w2 | 5 | 251 | 8 | 0 | 0.13 | 0.11 | 1 |
| primary/T2_K2/w3 | 5 | 251 | 8 | 0 | 0.11 | 0.12 | 1 |
| primary/T2_K2/w4 | 5 | 251 | 8 | 0 | 0.18 | 0.12 | 1 |
| primary/T2_K2/w5 | 5 | 251 | 8 | 0 | 0.14 | 0.12 | 1 |
| primary/T3_K3/w0 | 7 | 249 | 8 | 0 | 0.14 | 0.17 | 1 |
| primary/T3_K3/w1 | 7 | 249 | 8 | 0 | 0.08 | 0.14 | 1 |
| primary/T3_K3/w2 | 7 | 249 | 8 | 0 | 0.14 | 0.15 | 1 |
| primary/T3_K3/w3 | 7 | 249 | 8 | 0 | 0.12 | 0.07 | 1 |
| primary/T3_K3/w4 | 7 | 249 | 8 | 0 | 0.10 | 0.11 | 1 |
| primary/T3_K3/w5 | 7 | 249 | 8 | 0 | 0.11 | 0.11 | 1 |
| replication/T2_K2/w0 | 5 | 251 | 8 | 0 | 0.13 | 0.07 | 1 |
| replication/T2_K2/w1 | 5 | 251 | 8 | 0 | 0.10 | 0.11 | 1 |
| replication/T2_K2/w2 | 5 | 251 | 8 | 0 | 0.07 | 0.15 | 1 |
| replication/T2_K2/w3 | 5 | 251 | 8 | 0 | 0.10 | 0.15 | 1 |
| replication/T2_K2/w4 | 5 | 251 | 8 | 0 | 0.13 | 0.18 | 1 |
| replication/T2_K2/w5 | 5 | 251 | 8 | 0 | 0.11 | 0.09 | 1 |
| replication/T3_K3/w0 | 7 | 249 | 8 | 0 | 0.08 | 0.08 | 1 |
| replication/T3_K3/w1 | 7 | 249 | 8 | 0 | 0.10 | 0.16 | 1 |
| replication/T3_K3/w2 | 7 | 249 | 8 | 0 | 0.18 | 0.15 | 1 |
| replication/T3_K3/w3 | 7 | 249 | 8 | 0 | 0.12 | 0.08 | 1 |
| replication/T3_K3/w4 | 7 | 249 | 8 | 0 | 0.09 | 0.19 | 1 |
| replication/T3_K3/w5 | 10 | 246 | 8 | 0 | 0.07 | 0.14 | 1 |

## Limits

- constructed exact-length DNF worlds; the certificate is the best-of-5 greedy hitting set
- a one-row dependency is used by every action in the window; a per-action distinct dependency is not modelled
- the wrong-use count is an observability count (the model is wrong iff the drift is active and not yet detected), not a classifier re-run
- the timed adversary knows a public schedule and places the window between reads; the secret arms average over 100 schedules and blind placements
- the detection rates are empirical over those draws, checked against the analytic 1-(1-p)^w
- latency is counted in uses; wall-clock latency, money and query rate are unpriced
- the dev-only selection is a bounded choice over six designed policies, not a compounding or general-intelligence claim
- one host; 0 model calls; $0 API; 0 weights trained
- engine source withheld from the public bundle; the standalone verifier recomputes every value, hypothesis and verdict
- external reviewer NOT OBTAINED; no third-party audit; not general intelligence
