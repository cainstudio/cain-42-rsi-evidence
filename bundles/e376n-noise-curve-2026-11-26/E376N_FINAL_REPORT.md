# E376-N — final report

**NOT_SUPPORTED_NOISE_CURVE** · AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL

Generated 2026-11-26T17:00:32Z at `6e25ffd3b236bebbbfba3b8170419e63d66fa9b3`. 48 episodes.

## The rule

A lease's exactness is a curve in the read-noise rate, not a binary. Three independent reads extend the exact region; selective re-read extends it further; a clean second source is exact to 5%; a tolerance is never exact because a one-row drift is one mismatch.

## Curve (exact/24 primary)

| policy | 0.1% | 0.5% | 1% | 2% | 5% |
|---|---|---|---|---|---|
| SINGLE | 24 | 16 | 10 | 8 | 4 |
| R3 | 24 | 24 | 24 | 23 | 14 |
| SEL | 24 | 24 | 24 | 23 | 17 |
| DUAL_SOURCE | 24 | 24 | 24 | 24 | 24 |
| TOL1 | 0 | 4 | 10 | 4 | 4 |

## Hypotheses

| hypothesis | verdict | detail |
|---|---|---|
| H1_low_noise_exact | SUPPORTED | at 0.1% R3, SEL and DUAL_SOURCE are exact with at most 2 false revocations per mission |
| H2_r3_curve | NOT_SUPPORTED | R3 exact 24/24 at 1% and 14/24 at 5% |
| H3_sel_ge_r3 | SUPPORTED | SEL is at least as exact as R3 at every noise rate and strictly better at 5% |
| H4_dual_clean | SUPPORTED | the clean second source is exact at every noise rate up to 5% |
| H5_tolerance_blind | NOT_SUPPORTED | TOL1 is never exact and is wrong on at least 50 uses at every noise rate |
| H6_replication | NOT_SUPPORTED | replication curve: {'SINGLE': {'0.001': 23, '0.005': 20, '0.01': 15, '0.02': 11, '0.05': 2}, 'R3': {'0.001': 24, '0.005': 24, '0.01': 24, '0.02': 22, '0.05': 11}, 'SEL': {'0.001': 24, '0.005': 24, '0.01': 24, '0.02': 23, '0.05': 13}, 'DUAL_SOURCE': {'0.001': 24, '0.005': 24, '0.01': 24, '0.02': 24, '0.05': 24}, 'TOL1': {'0.001': 0, '0.005': 6, '0.01': 19, '0.02': 7, '0.05': 4}} |
| H7_external_review | BLOCKED | no external reviewer; no third-party audit |

## Limits

- constructed exact-length DNF worlds; one-row drifts only
- independent per-read noise; correlated noise is E340-E349 and E374-C
- the second source is clean by design in DUAL_SOURCE (a study control)
- the union lease is a fixed public order; TOL1 is a negative control
- labels are a design cost, not money or latency; one host; 0 model calls; $0 API
- engine source withheld; the standalone verifier recomputes the curve and hypotheses
- external reviewer NOT OBTAINED; no third-party audit; not general intelligence
