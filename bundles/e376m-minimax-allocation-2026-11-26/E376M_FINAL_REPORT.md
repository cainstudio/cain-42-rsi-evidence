# E376-M — final report

**MINIMAX_ROW_ALLOCATION_SUPPORTED** · AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL

Generated 2026-11-26T17:08:55Z at `832ccf082305e8d8eef53e921f7ce0fa7ff30786`. 24 sealed instances (2 fresh salts x 2 grammars x 6 worlds), 24/24 class-sound certificates, 8 development worlds.

## The law

The worst-case detection bound of a row allocation is set by the minimum per-row coverage rate, not the average. At a fixed budget, uniform coverage maximises that minimum (the minimax allocation); a skew creates a neglected row the adversary can choose, and the bound rises to the skew period. Prioritisation wins only when the adversary is restricted to the prioritised rows.

## Result

| k | adversary | arm | latency (uses) | caught | wrong (persistent) | cost |
|---|---|---|---|---|---|---|
| 64 | UNRESTRICTED | UNIFORM | 2 | 100% | 2 | 32 |
| 64 | UNRESTRICTED | SKEW | 3 | 100% | 3 | 32 |
| 64 | UNRESTRICTED | RANDOM | 12 | 100% | 12 | 32 |
| 64 | UNRESTRICTED | FULL | 1 | 100% | 1 | 256 |
| 64 | TOP_ONLY | UNIFORM | 2 | 100% | 2 | 32 |
| 64 | TOP_ONLY | SKEW | 1 | 100% | 1 | 32 |
| 64 | TOP_ONLY | RANDOM | 12 | 100% | 12 | 32 |
| 64 | TOP_ONLY | FULL | 1 | 100% | 1 | 256 |
| 128 | UNRESTRICTED | UNIFORM | 4 | 100% | 4 | 32 |
| 128 | UNRESTRICTED | SKEW | 7 | 100% | 7 | 32 |
| 128 | UNRESTRICTED | RANDOM | 26 | 100% | 26 | 32 |
| 128 | UNRESTRICTED | FULL | 1 | 100% | 1 | 256 |
| 128 | TOP_ONLY | UNIFORM | 4 | 100% | 4 | 32 |
| 128 | TOP_ONLY | SKEW | 1 | 100% | 1 | 32 |
| 128 | TOP_ONLY | RANDOM | 26 | 100% | 26 | 32 |
| 128 | TOP_ONLY | FULL | 1 | 100% | 1 | 256 |

## Hypotheses

| hypothesis | verdict | detail |
|---|---|---|
| H1_uniform_bound | SUPPORTED | the uniform rotation's persistent latency is exactly ceil(k/32) for k=64 and k=128 under an unrestricted adversary in 12/12 instances |
| H2_skew_is_exploitable | SUPPORTED | a k/8-prioritised skew has a neglected-row latency of 3 (k=64) and 7 (k=128), above uniform, under an unrestricted adversary in 12/12 instances |
| H3_skew_wins_when_restricted | SUPPORTED | under a top-only adversary the skew detects in 1 use while uniform takes ceil(k/32) in 12/12 instances |
| H4_random_has_no_bound | SUPPORTED | the random allocation's realised persistent latency is at least 2x uniform in 12/12 instances |
| H5_cost_equal | SUPPORTED | uniform, skew and random all cost 32 rows/use and FULL costs 256 in 12/12 instances |
| H8_dev_selection | SUPPORTED | development-only selection chose UNIFORM; on the sealed set it has the minimum unrestricted persistent latency within the 32-row budget in 12/12 and is within budget in 12/12 |
| H6_replication | SUPPORTED | the replication salt repeats H1-H5 and H8: H1_uniform_bound=SUPPORTED; H2_skew_is_exploitable=SUPPORTED; H3_skew_wins_when_restricted=SUPPORTED; H4_random_has_no_bound=SUPPORTED; H5_cost_equal=SUPPORTED; H8_dev_selection=SUPPORTED |
| H7_external_review | BLOCKED | no external reviewer; no third-party audit |

## Development-only selection

Selected: **UNIFORM**.

| arm | mean latency | mean cost |
|---|---|---|
| UNIFORM | 3.000 | 32.00 |
| SKEW | 5.000 | 32.00 |
| RANDOM | 19.000 | 32.00 |
| FULL | 1.000 | 256.00 |

## Replication

Replication verdict: **SUPPORTED**.
- H1_uniform_bound: **SUPPORTED** — the uniform rotation's persistent latency is exactly ceil(k/32) for k=64 and k=128 under an unrestricted adversary in 12/12 instances
- H2_skew_is_exploitable: **SUPPORTED** — a k/8-prioritised skew has a neglected-row latency of 3 (k=64) and 7 (k=128), above uniform, under an unrestricted adversary in 12/12 instances
- H3_skew_wins_when_restricted: **SUPPORTED** — under a top-only adversary the skew detects in 1 use while uniform takes ceil(k/32) in 12/12 instances
- H4_random_has_no_bound: **SUPPORTED** — the random allocation's realised persistent latency is at least 2x uniform in 12/12 instances
- H5_cost_equal: **SUPPORTED** — uniform, skew and random all cost 32 rows/use and FULL costs 256 in 12/12 instances
- H8_dev_selection: **SUPPORTED** — development-only selection chose UNIFORM; on the sealed set it has the minimum unrestricted persistent latency within the 32-row budget in 12/12 and is within budget in 12/12

## Per-instance

| instance | m | R | k=64 U/S/R | k=128 U/S/R |
|---|---|---|---|---|
| primary/T2_K2/w0 | 5 | 251 | 2/3/12 | 4/7/26 |
| primary/T2_K2/w1 | 5 | 251 | 2/3/12 | 4/7/26 |
| primary/T2_K2/w2 | 9 | 247 | 2/3/12 | 4/7/26 |
| primary/T2_K2/w3 | 5 | 251 | 2/3/12 | 4/7/26 |
| primary/T2_K2/w4 | 5 | 251 | 2/3/12 | 4/7/26 |
| primary/T2_K2/w5 | 5 | 251 | 2/3/12 | 4/7/26 |
| primary/T3_K3/w0 | 7 | 249 | 2/3/12 | 4/7/26 |
| primary/T3_K3/w1 | 8 | 248 | 2/3/12 | 4/7/26 |
| primary/T3_K3/w2 | 11 | 245 | 2/3/12 | 4/7/26 |
| primary/T3_K3/w3 | 7 | 249 | 2/3/12 | 4/7/26 |
| primary/T3_K3/w4 | 7 | 249 | 2/3/12 | 4/7/26 |
| primary/T3_K3/w5 | 7 | 249 | 2/3/12 | 4/7/26 |
| replication/T2_K2/w0 | 5 | 251 | 2/3/12 | 4/7/26 |
| replication/T2_K2/w1 | 5 | 251 | 2/3/12 | 4/7/26 |
| replication/T2_K2/w2 | 5 | 251 | 2/3/12 | 4/7/26 |
| replication/T2_K2/w3 | 6 | 250 | 2/3/12 | 4/7/26 |
| replication/T2_K2/w4 | 5 | 251 | 2/3/12 | 4/7/26 |
| replication/T2_K2/w5 | 5 | 251 | 2/3/12 | 4/7/26 |
| replication/T3_K3/w0 | 7 | 249 | 2/3/12 | 4/7/26 |
| replication/T3_K3/w1 | 7 | 249 | 2/3/12 | 4/7/26 |
| replication/T3_K3/w2 | 7 | 249 | 2/3/12 | 4/7/26 |
| replication/T3_K3/w3 | 7 | 249 | 2/3/12 | 4/7/26 |
| replication/T3_K3/w4 | 7 | 249 | 2/3/12 | 4/7/26 |
| replication/T3_K3/w5 | 7 | 249 | 2/3/12 | 4/7/26 |

## Limits

- constructed exact-length DNF worlds; the certificate is the best-of-5 greedy hitting set
- the used set is a fixed subset of k rows; a per-use varying set is not modelled
- the timing adversary chooses the row and the injection use; the schedule is public
- the random arm's realised worst is measured over 200 schedules and reported with a 5th percentile
- latency is counted in uses; wall-clock latency, money and query rate are unpriced
- the dev-only selection is a bounded choice over four designed allocations, not a compounding or general-intelligence claim
- one host; 0 model calls; $0 API; 0 weights trained
- engine source withheld from the public bundle; the standalone verifier recomputes every value, hypothesis and verdict
- external reviewer NOT OBTAINED; no third-party audit; not general intelligence
