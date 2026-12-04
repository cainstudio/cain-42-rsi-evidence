# E368-X — final report

**NOT_SUPPORTED_EXCEPTION_RECOVERY** · AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL

Generated 2026-11-26T14:51:25Z at `039426f828a6a8ed38ebf0e2bdb8ab69e9b73656`. 24 instances x 60 uses; second one-row drift at use 10.

## The rule

An exception model (R0, E) is certified by reading every row outside E: if it matches there, and the exceptions are the rows where the observed function differs, the model is exact. A base-rule certificate only separates base rules; it does not certify the exception layer.

## Result

| metric | PERMANENT | LEASE_CERT | LEASE_32 | LEASE_COMPLEMENT | FULL_EACH |
|---|---|---|---|---|---|
| wrong_uses_mean | 50.0 | 50.0 | 3.0833333333333335 | 3.1666666666666665 | 0.0 |
| wrong_uses_max | 50 | 50 | 7 | 7 | 0 |
| detection_use_mean | 60.0 | 60.0 | 13.083333333333334 | 13.166666666666666 | 10.0 |
| labels_per_use_mean | 0.0 | 6.541666666666667 | 32.0 | 32.0 | 256.0 |
| final_correct | 0 | 0 | 24 | 24 | 24 |

Certification cost (mean): FULL_COMPLEMENT 255.0, BASE_CERT 6.541666666666667, SAMPLE_64 64.0.

## Hypotheses

| hypothesis | verdict | detail |
|---|---|---|
| H1_full_complement_sound | SUPPORTED | the 255-row complement audit accepts the exact exception model in 12/12 instances |
| H2_base_certificate_blind | SUPPORTED | re-reading only the base certificate leaves the model wrong on all 50 post-drift uses in 12/12 instances |
| H3_rotating_lease_bound | SUPPORTED | the 32-row full rotation bounds wrong uses to 7 in 12/12 instances (mean 3.25) |
| H4_complement_lease | SUPPORTED | the complement rotation bounds wrong uses to 7 and ends exact in 12/12 instances |
| H5_price_of_cheap_audit | NOT_SUPPORTED | the base certificate costs at most 5% of the 255-row complement audit in 11/12 instances |
| H6_replication | SUPPORTED | replication repeats H1-H5: H1_full_complement_sound=SUPPORTED; H2_base_certificate_blind=SUPPORTED; H3_rotating_lease_bound=SUPPORTED; H4_complement_lease=SUPPORTED; H5_price_of_cheap_audit=SUPPORTED |
| H7_external_review | BLOCKED | no external reviewer; no third-party audit |

## Limits

- constructed exact-length DNF worlds; one-row out-of-class drifts only
- the exception set is the detected row; a drift that changes rows after the alarm is the second drift, not part of the first recovery
- certification is a one-time audit at acceptance; a later change needs a use-time lease
- the full complement audit costs 255 labels; the base certificate is cheap but cannot see a change outside it
- the rotating leases are fixed public orders; a hidden order would change the mean, not the bound
- labels are a design cost, not money or latency; one host; 0 model calls; $0 API
- engine source withheld; the standalone verifier recomputes latency, wrong uses, costs and hypotheses
- external reviewer NOT OBTAINED; no third-party audit; not general intelligence
