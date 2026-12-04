# E369-U — final report

**EXCEPTION_LEASE_UNION_SUPPORTED** · AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL

Generated 2026-11-26T15:18:38Z at `551b400cea7e6c15edab8b16c1b4919110e38857`. 48 episodes (24 instances x OUTSIDE/INSIDE).

## The rule

A lease over E union a rotation of R \ E reads every row within ceil(|R \ E|/32) uses. A complement-only lease never reads E, and an E-only lease never reads R \ E; neither covers both drift directions.

## Result

| metric | PERMANENT | COMPLEMENT_ONLY | E_ONLY | UNION | FULL |
|---|---|---|---|---|---|
| wrong_uses_mean | 50.0 | 26.458333333333332 | 25.0 | 1.4583333333333333 | 0.0 |
| wrong_uses_max | 50 | 50 | 50 | 7 | 0 |
| labels_per_use_mean | 0.0 | 32.0 | 0.5916666666666667 | 32.97569444444444 | 256.0 |
| final_correct | 0 | 24 | 24 | 48 | 48 |

## By drift

OUTSIDE mean wrong: {"PERMANENT": 50.0, "COMPLEMENT_ONLY": 2.9166666666666665, "E_ONLY": 50.0, "UNION": 2.9166666666666665, "FULL": 0.0}
INSIDE mean wrong: {"PERMANENT": 50.0, "COMPLEMENT_ONLY": 50.0, "E_ONLY": 0.0, "UNION": 0.0, "FULL": 0.0}

## Hypotheses

| hypothesis | verdict | detail |
|---|---|---|
| H1_complement_blind_inside | SUPPORTED | the complement-only lease catches outside in 12/12 and leaves the model wrong on all 50 uses inside in 12/12 |
| H2_e_only_blind_outside | SUPPORTED | re-reading only E catches inside in 12/12 and leaves the model wrong on all 50 uses outside in 12/12 |
| H3_union_covers_both | SUPPORTED | the union lease is exact inside and bounded to 7 outside in 24/24 episodes |
| H4_union_cost | SUPPORTED | the union lease stays at most 14% of a full check in 24/24 episodes |
| H5_union_exact_after | SUPPORTED | the union lease ends exact after re-recovery in 24/24 episodes |
| H6_replication | SUPPORTED | replication repeats H1-H5: H1_complement_blind_inside=SUPPORTED; H2_e_only_blind_outside=SUPPORTED; H3_union_covers_both=SUPPORTED; H4_union_cost=SUPPORTED; H5_union_exact_after=SUPPORTED |
| H7_external_review | BLOCKED | no external reviewer; no third-party audit |

## Limits

- constructed exact-length DNF worlds; one-row drifts only
- the exception set is the detected row; the second drift is either a new row or the same row reverted
- a mismatch toggles exception membership; a change that is not a single row is not modelled
- the union lease is a fixed public order; a hidden order changes the mean, not the bound
- labels are a design cost, not money or latency; one host; 0 model calls; $0 API
- engine source withheld; the standalone verifier recomputes latency, wrong uses, costs and hypotheses
- external reviewer NOT OBTAINED; no third-party audit; not general intelligence
