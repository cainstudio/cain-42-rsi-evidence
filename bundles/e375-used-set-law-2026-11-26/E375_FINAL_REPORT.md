# E375 — final report

**USED_SET_LAW_SUPPORTED** · AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL

Generated 2026-11-26T16:41:38Z at `00e110d6323fbb41332af2238fd4550c0c61f1f3`. 24 sealed instances (2 fresh salts x 2 grammars x 6 worlds), 24/24 class-sound certificates, 8 development worlds.

## The law

The exact boundary check reads all k rows of the used set U and catches every transient at a cost of k rows per use. Reading 32 of a used set with k<=32 is the whole set; with k>32 it is a sample with per-use probability 32/k, so correct detection degrades to a sampling rate again. A fixed rotation over U guarantees detection within ceil(k/32) uses (shorter than the 8-use world cycle for every k<256), while a timed adversary can still place a window between its reads. At the same 32-row cost, scoping to U beats sampling the whole world.

## Result (all instances, w=1 / persistent)

| k | arm | cost | caught (w1) | wrong (w1) | wrong (persistent) |
|---|---|---|---|---|---|
| 2 | USED_ALL | 2 | 100.0% | 0.00 | 0.00 |
| 2 | USED_SAMPLE32 | 2 | 100.0% | 0.00 | 0.00 |
| 2 | USED_ROTATE32 | 2 | 100.0% | 0.00 | 0.00 |
| 2 | WORLD_32 | 32 | 12.5% | 0.88 | 6.18 |
| 2 | FULL | 256 | 100.0% | 0.00 | 0.00 |
| 8 | USED_ALL | 8 | 100.0% | 0.00 | 0.00 |
| 8 | USED_SAMPLE32 | 8 | 100.0% | 0.00 | 0.00 |
| 8 | USED_ROTATE32 | 8 | 100.0% | 0.00 | 0.00 |
| 8 | WORLD_32 | 32 | 12.5% | 0.88 | 6.18 |
| 8 | FULL | 256 | 100.0% | 0.00 | 0.00 |
| 32 | USED_ALL | 32 | 100.0% | 0.00 | 0.00 |
| 32 | USED_SAMPLE32 | 32 | 100.0% | 0.00 | 0.00 |
| 32 | USED_ROTATE32 | 32 | 100.0% | 0.00 | 0.00 |
| 32 | WORLD_32 | 32 | 12.5% | 0.88 | 6.18 |
| 32 | FULL | 256 | 100.0% | 0.00 | 0.00 |
| 64 | USED_ALL | 64 | 100.0% | 0.00 | 0.00 |
| 64 | USED_SAMPLE32 | 32 | 50.0% | 0.50 | 0.98 |
| 64 | USED_ROTATE32 | 32 | 0.0% | 1.00 | 1.00 |
| 64 | WORLD_32 | 32 | 12.5% | 0.88 | 6.18 |
| 64 | FULL | 256 | 100.0% | 0.00 | 0.00 |

## Hypotheses

| hypothesis | verdict | detail |
|---|---|---|
| H1_used_set_is_exact | SUPPORTED | reading all k rows of the used set catches every window with 0 wrong uses in 144/144 cases |
| H2_32_covers_a_small_used_set | SUPPORTED | for k<=32, reading 32 rows of U (sample and rotation) is the whole set: 0 wrong in 108/108 cases |
| H3_partial_used_is_sampling | SUPPORTED | for k=64, reading 32 of U catches a 1-use transient with rate 0.5 in 12/12 and leaves ~1 wrong use for a persistent drift in 12/12 |
| H4_used_rotation_shortens_the_cycle | SUPPORTED | the fixed rotation over U has cycle 1 for k<=32 (W1 caught in 12/12) and 2 for k=64 (W1 missed in 12/12); a persistent drift is caught within the cycle in 12/12 |
| H5_scoping_beats_the_world | SUPPORTED | at the same 32-row cost, reading U catches at least 4x the world sample's W1 rate in 48/48 cases |
| H8_dev_selection | SUPPORTED | development-only selection chose USED_ALL; on the sealed set it has the minimum W1 wrong uses in 12/12 and stays within 1.10x k in 12/12 |
| H6_replication | SUPPORTED | the replication salt repeats H1-H5 and H8: H1_used_set_is_exact=SUPPORTED; H2_32_covers_a_small_used_set=SUPPORTED; H3_partial_used_is_sampling=SUPPORTED; H4_used_rotation_shortens_the_cycle=SUPPORTED; H5_scoping_beats_the_world=SUPPORTED; H8_dev_selection=SUPPORTED |
| H7_external_review | BLOCKED | no external reviewer; no third-party audit |

## Development-only selection

Selected: **USED_ALL**. Rule: min mean wrong uses on W1+PERSISTENT at k=8 and k=64 among arms at <= 1.10x the mean used-set cost (36 rows); tie -> min cost; tie -> arm order.

| arm | mean wrong | mean cost |
|---|---|---|
| USED_ALL | 0.000 | 36.00 |
| USED_SAMPLE32 | 0.371 | 20.00 |
| USED_ROTATE32 | 0.500 | 20.00 |
| WORLD_32 | 3.529 | 32.00 |
| FULL | 0.000 | 256.00 |

## Replication

Replication verdict: **SUPPORTED**.
- H1_used_set_is_exact: **SUPPORTED** — reading all k rows of the used set catches every window with 0 wrong uses in 144/144 cases
- H2_32_covers_a_small_used_set: **SUPPORTED** — for k<=32, reading 32 rows of U (sample and rotation) is the whole set: 0 wrong in 108/108 cases
- H3_partial_used_is_sampling: **SUPPORTED** — for k=64, reading 32 of U catches a 1-use transient with rate 0.5 in 12/12 and leaves ~1 wrong use for a persistent drift in 12/12
- H4_used_rotation_shortens_the_cycle: **SUPPORTED** — the fixed rotation over U has cycle 1 for k<=32 (W1 caught in 12/12) and 2 for k=64 (W1 missed in 12/12); a persistent drift is caught within the cycle in 12/12
- H5_scoping_beats_the_world: **SUPPORTED** — at the same 32-row cost, reading U catches at least 4x the world sample's W1 rate in 48/48 cases
- H8_dev_selection: **SUPPORTED** — development-only selection chose USED_ALL; on the sealed set it has the minimum W1 wrong uses in 12/12 and stays within 1.10x k in 12/12

## D1 — the v1 near-miss (preserved)

v1 verdict: **NOT_SUPPORTED** — its sampled-arm failure count included the detecting use, so the k≤32 sample arm read 1 wrong use instead of 0 and H2/H6 failed. v2 was frozen before its own run with fresh salts and fixes the count. v1 rows are unchanged.

## Per-instance

| instance | m | R | k=64 used-all | k=64 sample | k=64 rotate | k=64 world |
|---|---|---|---|---|---|---|
| primary/T2_K2/w0 | 5 | 251 | 1 | 0.50 | 0 | 0.12 |
| primary/T2_K2/w1 | 5 | 251 | 1 | 0.50 | 0 | 0.12 |
| primary/T2_K2/w2 | 5 | 251 | 1 | 0.50 | 0 | 0.12 |
| primary/T2_K2/w3 | 9 | 247 | 1 | 0.50 | 0 | 0.12 |
| primary/T2_K2/w4 | 5 | 251 | 1 | 0.50 | 0 | 0.12 |
| primary/T2_K2/w5 | 5 | 251 | 1 | 0.50 | 0 | 0.12 |
| primary/T3_K3/w0 | 8 | 248 | 1 | 0.50 | 0 | 0.12 |
| primary/T3_K3/w1 | 7 | 249 | 1 | 0.50 | 0 | 0.12 |
| primary/T3_K3/w2 | 7 | 249 | 1 | 0.50 | 0 | 0.12 |
| primary/T3_K3/w3 | 7 | 249 | 1 | 0.50 | 0 | 0.12 |
| primary/T3_K3/w4 | 7 | 249 | 1 | 0.50 | 0 | 0.12 |
| primary/T3_K3/w5 | 7 | 249 | 1 | 0.50 | 0 | 0.12 |
| replication/T2_K2/w0 | 5 | 251 | 1 | 0.50 | 0 | 0.12 |
| replication/T2_K2/w1 | 5 | 251 | 1 | 0.50 | 0 | 0.12 |
| replication/T2_K2/w2 | 9 | 247 | 1 | 0.50 | 0 | 0.12 |
| replication/T2_K2/w3 | 5 | 251 | 1 | 0.50 | 0 | 0.12 |
| replication/T2_K2/w4 | 5 | 251 | 1 | 0.50 | 0 | 0.12 |
| replication/T2_K2/w5 | 5 | 251 | 1 | 0.50 | 0 | 0.12 |
| replication/T3_K3/w0 | 7 | 249 | 1 | 0.50 | 0 | 0.12 |
| replication/T3_K3/w1 | 8 | 248 | 1 | 0.50 | 0 | 0.12 |
| replication/T3_K3/w2 | 11 | 245 | 1 | 0.50 | 0 | 0.12 |
| replication/T3_K3/w3 | 7 | 249 | 1 | 0.50 | 0 | 0.12 |
| replication/T3_K3/w4 | 7 | 249 | 1 | 0.50 | 0 | 0.12 |
| replication/T3_K3/w5 | 7 | 249 | 1 | 0.50 | 0 | 0.12 |

## Limits

- constructed exact-length DNF worlds; the certificate is the best-of-5 greedy hitting set
- every use depends on the same fixed used set U of k rows; per-use varying dependency sets are not modelled
- the wrong-use count is an observability count, not a classifier re-run
- the sample and the world arms are independent per use; the rotation is a fixed public order
- every value is closed-form over the window start, not sampled
- latency is counted in uses; wall-clock latency, money and query rate are unpriced
- the dev-only selection is a bounded choice over five designed policies, not a compounding or general-intelligence claim
- one host; 0 model calls; $0 API; 0 weights trained
- engine source withheld from the public bundle; the standalone verifier recomputes every value, hypothesis and verdict
- external reviewer NOT OBTAINED; no third-party audit; not general intelligence
