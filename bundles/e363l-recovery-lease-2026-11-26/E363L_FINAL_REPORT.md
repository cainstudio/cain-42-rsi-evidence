# E363-L — final report

**RECOVERY_LEASE_SUPPORTED** · AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL

Generated 2026-11-26T13:54:32Z at `5ab18ce7e7b7858035a9f78d3be0a992f69f7c01`. 24 instances x 60 uses; second one-row out-of-class drift at use 10.

## The rule

A recovered rule is a lease. A rotating check of S rows per use reads every row within ceil(256/S) uses, so a later one-row drift is detected within that bound; a permanent rule has no such bound and a random lease has no deterministic one.

## Result

| metric | PERMANENT | SAMPLE_32 | ROTATE_32 | LEASE_8 | FULL |
|---|---|---|---|---|---|
| wrong_uses_mean | 50.0 | 7.791666666666667 | 3.0 | 13.0 | 0.0 |
| wrong_uses_max | 50 | 29 | 7 | 31 | 0 |
| detection_use_mean | 60.0 | 17.791666666666668 | 13.0 | 23.0 | 10.0 |
| labels_per_use_mean | 0.0 | 32.0 | 32.0 | 8.0 | 256.0 |
| final_correct | 0 | 24 | 24 | 24 | 24 |
| any_wrong | 24 | 22 | 23 | 24 | 0 |

## Hypotheses

| hypothesis | verdict | detail |
|---|---|---|
| H1_permanent_always_wrong | SUPPORTED | PERMANENT is wrong on all 50 uses after the second drift in 12/12 instances |
| H2_sample_lease_wrong | SUPPORTED | a 32-row random lease has at least one wrong use in 10/12 instances |
| H3_rotating_lease_bound | SUPPORTED | a 32-row rotating lease has at most 7 wrong uses in 12/12 instances (mean 3.33) |
| H4_rotating_lease_cost | SUPPORTED | 32 rows per use is at most 15% of a full check in 12/12 instances |
| H5_rerecovery_exact | SUPPORTED | after re-recovery the model is exact and no further use is wrong in 12/12 instances |
| H6_replication | SUPPORTED | replication repeats H1-H5: H1_permanent_always_wrong=SUPPORTED; H2_sample_lease_wrong=SUPPORTED; H3_rotating_lease_bound=SUPPORTED; H4_rotating_lease_cost=SUPPORTED; H5_rerecovery_exact=SUPPORTED |
| H7_external_review | BLOCKED | no external reviewer; no third-party audit |

## Deviations

- **D1** (pre-result): The first engine pass built the lease rotation from the 256-m non-certificate rows, so the check crashed with an IndexError at the end of the rotation. No mission or result was written. The lease now uses a full 256-row permutation; no hypothesis, threshold, salt, world or design changed. Engine hash a986252... -> f65926592bc1bebef208ee5f61236cf8c82f2440bd4c8c2b198be3b1d3d15d02.
- **D2** (pre-result): The 24 missions completed but the report step crashed before writing E363L_RUN_REPORT.json: the per-set evaluator returned a 'counts' tuple that the replication loop treated as a hypothesis. The tuple was removed. No mission, measurement, hypothesis, threshold, salt, world or design changed. Engine hash bdd... -> 5efff64a600282992dcd69b3ff2675731ea4edb2063df1134df7e38bd72371c2.

## Limits

- constructed exact-length DNF worlds; one-row out-of-class drifts only
- the first recovery trusts the detected row set (E361-R); a drift that changes rows after the alarm is the second drift, not part of the first recovery
- uses apply the rule to the whole 256-row input space; a use is wrong on any mismatch
- the rotating lease is a fixed public order; a hidden order would change the mean, not the bound
- labels are a design cost, not money or latency; one host; 0 model calls; $0 API
- engine source withheld; the standalone verifier recomputes rotation latency, wrong uses and hypotheses
- external reviewer NOT OBTAINED; no third-party audit; not general intelligence
