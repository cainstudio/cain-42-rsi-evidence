# E374-C — final report

**NOT_SUPPORTED_READ_INDEPENDENCE** · AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL

Generated 2026-11-26T16:39:28Z at `00e110d6323fbb41332af2238fd4550c0c61f1f3`. 48 episodes.

## The rule

A majority of three reads removes one independent noisy read. It does not remove a fault shared by all three; a second independent source does, but a fault in the world is shared by both sources and cannot be repaired by source diversity.

## Key cells

| policy | wrong mean | false rev mean | labels/use | final exact |
|---|---|---|---|---|
| INDEP_R3 | 19.44 | 9.08 | 99.32 | 31/48 |
| SINGLE_SHARED | 54.21 | 5.44 | 34.21 | 5/48 |
| SHARED_R3 | 54.21 | 5.44 | 102.63 | 5/48 |
| DUAL_SOURCE | 2.31 | 0.00 | 197.79 | 48/48 |
| DUAL_WORLD | 52.54 | 6.60 | 205.17 | 6/48 |

## Hypotheses

| hypothesis | verdict | detail |
|---|---|---|
| H1_independent_reads_work | NOT_SUPPORTED | INDEP_R3 exact and clean in 0/24 |
| H2_shared_read_fault_breaks_majority | SUPPORTED | SHARED_R3 exact and clean in 0/24 |
| H3_second_source_repairs_source_fault | SUPPORTED | DUAL_SOURCE exact and clean in 24/24 |
| H4_world_fault_defeats_both_sources | NOT_SUPPORTED | DUAL_WORLD fails in 21/24 |
| H5_second_source_cost | SUPPORTED | the second source costs at most twice the three-read majority |
| H6_replication | NOT_SUPPORTED | replication: INDEP_R3 exact and clean in 0/24; SHARED_R3 exact and clean in 0/24; DUAL_SOURCE exact and clean in 24/24; DUAL_WORLD fails in 21/24 |
| H7_external_review | BLOCKED | no external reviewer; no third-party audit |

## Disclosure D1

The first run gave the second source 5% independent noise, but the preregistration specifies a clean second source. The v1 report and freeze are preserved; the second source is now clean. No other design, threshold, salt, world or hypothesis changed.

## Limits

- constructed exact-length DNF worlds; one-row drifts only
- the shared fault is one 5% channel; correlated multi-channel models are not tested
- the second source is clean by design in DUAL_SOURCE (a study control, not a free lunch)
- the union lease is a fixed public order; tie = no change
- labels are a design cost, not money or latency; one host; 0 model calls; $0 API
- engine source withheld; the standalone verifier recomputes the arithmetic and hypotheses
- external reviewer NOT OBTAINED; no third-party audit; not general intelligence
