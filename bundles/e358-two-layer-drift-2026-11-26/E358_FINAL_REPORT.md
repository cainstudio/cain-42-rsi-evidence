# E358 — final report

**TWO_LAYER_DRIFT_DEFENCE_SUPPORTED** · AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL

Generated 2026-11-26T13:03:15Z at `f5fd4f924e215a19b98996bd729ba3a2cbe9aa35`. 24 instances (2 salts x 2 grammars x 6 worlds), 24/24 class-sound certificates.

## Design

For any changed row set D != empty, the union of the certificate rows C and the rotating sweep over R detects the change within ceil(|R|/S) rounds: C catches D∩C in round 1, and the rotation reaches every row of D∩R by the end of the cycle.

The certificate is the best-of-5 greedy hitting set over the declared class. The sweep is a fixed public rotation over the 256-m rows the certificate does not own, S=32 rows per round. One-row and two-row drifts are enumerated exhaustively per instance, not sampled.

## Result

| quantity | primary | replication | all |
|---|---|---|---|
| mean_m | 7.666666666666667 | 6.333333333333333 | 7.0 |
| mean_R | 248.33333333333334 | 249.66666666666666 | 249.0 |
| mean_cycle | 8.0 | 8.0 | 8.0 |
| class_sound | 12 | 12 | 24 |
| single_guarantee | 12 | 12 | 24 |
| pair_guarantee | 12 | 12 | 24 |
| lease_mean | 0.6683792109012208 | 0.6662360799128356 | 0.6673076454070282 |
| lease_mc_mean | 0.6694583333333334 | 0.6629166666666667 | 0.6661875 |
| hidden_ratio_mean | 0.5488710015864172 | 0.551380860189001 | 0.5501259308877091 |
| frontier_ratio_at_8_mean | 0.15364583333333334 | 0.1494140625 | 0.15152994791666666 |
| frontier_ratio_at_8_max | 0.19140625 | 0.1640625 | 0.19140625 |

## Hypotheses

| hypothesis | verdict | detail |
|---|---|---|
| H1_in_class_round1 | SUPPORTED | the certificate is class-sound and catches an in-class drift in round 1 in 12/12 instances |
| H2_single_row_guarantee | SUPPORTED | the public rotation catches every one-row and two-row drift within ceil(|R|/S) in 12/12 instances (exhaustive over all 256 rows and all 32,640 pairs) |
| H3_rotation_beats_lease | SUPPORTED | at the cycle horizon the rotation detects with probability 1.0 and the i.i.d. lease with at most 0.6866 in 12/12 instances |
| H4_hidden_permutation_latency | SUPPORTED | a hidden random permutation has expected latency at most 0.60x the strategic worst case in 12/12 instances |
| H5_cost_latency_frontier | SUPPORTED | guaranteeing detection within 8 rounds costs at most 0.30x a full sweep in 12/12 instances |
| H6_replication | SUPPORTED | the replication salt repeats H1-H5: H1_in_class_round1=SUPPORTED; H2_single_row_guarantee=SUPPORTED; H3_rotation_beats_lease=SUPPORTED; H4_hidden_permutation_latency=SUPPORTED; H5_cost_latency_frontier=SUPPORTED |
| H7_external_review | BLOCKED | no external reviewer; no third-party audit |

## Replication

Replication verdict: **SUPPORTED**.
- H1_in_class_round1: **SUPPORTED** — the certificate is class-sound and catches an in-class drift in round 1 in 12/12 instances
- H2_single_row_guarantee: **SUPPORTED** — the public rotation catches every one-row and two-row drift within ceil(|R|/S) in 12/12 instances (exhaustive over all 256 rows and all 32,640 pairs)
- H3_rotation_beats_lease: **SUPPORTED** — at the cycle horizon the rotation detects with probability 1.0 and the i.i.d. lease with at most 0.6736 in 12/12 instances
- H4_hidden_permutation_latency: **SUPPORTED** — a hidden random permutation has expected latency at most 0.60x the strategic worst case in 12/12 instances
- H5_cost_latency_frontier: **SUPPORTED** — guaranteeing detection within 8 rounds costs at most 0.30x a full sweep in 12/12 instances

## Per-instance

| instance | m | R | cycle | round-1 rows | single max | pair max | hidden mean | lease at cycle | frontier@8 |
|---|---|---|---|---|---|---|---|---|---|
| primary/T2_K2/w0 | 5 | 251 | 8 | 37 | 8 | 8 | 4.430 | 0.6641 | 0.1445 |
| primary/T2_K2/w1 | 5 | 251 | 8 | 37 | 8 | 8 | 4.430 | 0.6641 | 0.1445 |
| primary/T2_K2/w2 | 5 | 251 | 8 | 37 | 8 | 8 | 4.430 | 0.6641 | 0.1445 |
| primary/T2_K2/w3 | 5 | 251 | 8 | 37 | 8 | 8 | 4.430 | 0.6641 | 0.1445 |
| primary/T2_K2/w4 | 5 | 251 | 8 | 37 | 8 | 8 | 4.430 | 0.6641 | 0.1445 |
| primary/T2_K2/w5 | 5 | 251 | 8 | 37 | 8 | 8 | 4.430 | 0.6641 | 0.1445 |
| primary/T3_K3/w0 | 19 | 237 | 8 | 51 | 8 | 8 | 4.219 | 0.6866 | 0.1914 |
| primary/T3_K3/w1 | 7 | 249 | 8 | 39 | 8 | 8 | 4.402 | 0.6673 | 0.1523 |
| primary/T3_K3/w2 | 11 | 245 | 8 | 43 | 8 | 8 | 4.343 | 0.6736 | 0.1641 |
| primary/T3_K3/w3 | 11 | 245 | 8 | 43 | 8 | 8 | 4.343 | 0.6736 | 0.1641 |
| primary/T3_K3/w4 | 7 | 249 | 8 | 39 | 8 | 8 | 4.402 | 0.6673 | 0.1523 |
| primary/T3_K3/w5 | 7 | 249 | 8 | 39 | 8 | 8 | 4.402 | 0.6673 | 0.1523 |
| replication/T2_K2/w0 | 5 | 251 | 8 | 37 | 8 | 8 | 4.430 | 0.6641 | 0.1445 |
| replication/T2_K2/w1 | 5 | 251 | 8 | 37 | 8 | 8 | 4.430 | 0.6641 | 0.1445 |
| replication/T2_K2/w2 | 5 | 251 | 8 | 37 | 8 | 8 | 4.430 | 0.6641 | 0.1445 |
| replication/T2_K2/w3 | 5 | 251 | 8 | 37 | 8 | 8 | 4.430 | 0.6641 | 0.1445 |
| replication/T2_K2/w4 | 5 | 251 | 8 | 37 | 8 | 8 | 4.430 | 0.6641 | 0.1445 |
| replication/T2_K2/w5 | 5 | 251 | 8 | 37 | 8 | 8 | 4.430 | 0.6641 | 0.1445 |
| replication/T3_K3/w0 | 7 | 249 | 8 | 39 | 8 | 8 | 4.402 | 0.6673 | 0.1523 |
| replication/T3_K3/w1 | 7 | 249 | 8 | 39 | 8 | 8 | 4.402 | 0.6673 | 0.1523 |
| replication/T3_K3/w2 | 7 | 249 | 8 | 39 | 8 | 8 | 4.402 | 0.6673 | 0.1523 |
| replication/T3_K3/w3 | 11 | 245 | 8 | 43 | 8 | 8 | 4.343 | 0.6736 | 0.1641 |
| replication/T3_K3/w4 | 7 | 249 | 8 | 39 | 8 | 8 | 4.402 | 0.6673 | 0.1523 |
| replication/T3_K3/w5 | 7 | 249 | 8 | 39 | 8 | 8 | 4.402 | 0.6673 | 0.1523 |

## Limits

- constructed exact-length DNF worlds; the certificate is the best-of-5 greedy hitting set, not the exact minimum
- drift is a changed truth table; truth-preserving rewrites are not drift and are not counted
- the auditor is truthful and exact; per-label noise and a coherent decoy are out of scope
- the sweep detects change; it does not by itself identify the new rule
- latency is measured in verification rounds; wall-clock latency, money and query rate are unpriced
- one host; 0 model calls; $0 API; 0 weights trained
- engine source withheld from the public bundle; the standalone verifier recomputes the tables and hypotheses
- external reviewer NOT OBTAINED; no third-party audit; not general intelligence
