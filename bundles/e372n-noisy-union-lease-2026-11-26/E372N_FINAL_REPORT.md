# E372-N — final report

**NOISY_UNION_LEASE_MAPPED** · AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL

Generated 2026-11-26T15:52:27Z at `c47c5241f9272cd4171540eb0874b8d84b93cc85`. 48 episodes.

## The rule

A lease that toggles an exception on a single read is only as reliable as the read. A majority of three reads removes a single noisy read; a tolerance that ignores one mismatch cannot see a one-row drift.

## Key cells

| cell | wrong mean | false rev mean | labels/use | final exact |
|---|---|---|---|---|
| SINGLE@0.0 | 2.04 | 0.00 | 32.97 | 48/48 |
| R3@0.0 | 2.04 | 0.00 | 98.90 | 48/48 |
| SEL@0.0 | 2.04 | 0.00 | 33.00 | 48/48 |
| TOL1@0.0 | 50.00 | 0.00 | 33.00 | 0/48 |
| FULL@0.0 | 0.00 | 0.00 | 256.00 | 48/48 |
| SINGLE@0.01 | 23.25 | 10.21 | 33.16 | 25/48 |
| R3@0.01 | 2.54 | 0.46 | 98.92 | 48/48 |
| SEL@0.01 | 2.35 | 0.31 | 33.65 | 48/48 |
| SINGLE@0.05 | 53.52 | 5.88 | 34.15 | 3/48 |
| R3@0.05 | 20.50 | 8.52 | 99.19 | 25/48 |
| SEL@0.05 | 13.92 | 7.29 | 36.73 | 36/48 |
| FULL@0.05 | 60.00 | 1.00 | 256.00 | 0/48 |

## Hypotheses

| hypothesis | verdict | detail |
|---|---|---|
| H1_clean_lease | SUPPORTED | with a truthful check every checking policy is exact with 0 false revocations in 24/24 episodes |
| H2_single_noise_false_revocations | SUPPORTED | at 1% noise SINGLE false-revokes in 24/24 episodes while R3 has at most 2 false revocations and is exact in 24/24 |
| H3_selective_is_cheaper | SUPPORTED | at 5% noise SEL costs at most 70% of R3 in 24/24 episodes |
| H4_tolerance_hides_drift | SUPPORTED | TOL1 is wrong on all 50 post-drift uses with a truthful check in 24/24 episodes |
| H5_union_coverage_kept | SUPPORTED | the union lease remains exact after re-recovery with a truthful check |
| H6_replication | SUPPORTED | replication repeats H1-H5: H1_clean_lease=SUPPORTED; H2_single_noise_false_revocations=SUPPORTED; H3_selective_is_cheaper=SUPPORTED; H4_tolerance_hides_drift=SUPPORTED; H5_union_coverage_kept=SUPPORTED |
| H7_external_review | BLOCKED | no external reviewer; no third-party audit |

## Limits

- constructed exact-length DNF worlds; one-row drifts only
- per-read noise is independent and memoryless; correlated noise is E340–E349
- the union lease is a fixed public order; a hidden order changes the mean, not the bound
- a false revocation toggles exception membership; a re-read policy is not modelled to roll it back
- labels are a design cost, not money or latency; one host; 0 model calls; $0 API
- engine source withheld; the standalone verifier recomputes the policy arithmetic and hypotheses
- external reviewer NOT OBTAINED; no third-party audit; not general intelligence
