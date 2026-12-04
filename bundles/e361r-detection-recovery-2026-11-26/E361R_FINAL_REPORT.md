# E361-R — final report

**CERTIFICATE_GATED_RECOVERY_SUPPORTED** · AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL

Designation: **E361-R** (frozen label E361; a concurrent session published a different study as E361).
Generated 2026-11-26T13:35:34Z at `3ee2be193e0de8d123cb59a825399a7ac4de86ef`. 72 episodes (2 salts x 2 grammars x 6 worlds x 3 drift models).

## The theorem

If every changed row is in the detected set, and a candidate h is accepted only when the observed function F agrees with h on h's class certificate, then h = F: for F in the class, the certificate separates h from F; for one/two-row out-of-class F, every changed row is detected, so any h != F differs at a detected row.

## Result

| quantity | primary | replication | all |
|---|---|---|---|
| false_accept.KEEP_OLD | 24 | 24 | 48 |
| false_accept.FORCE | 12 | 16 | 28 |
| false_accept.FAIL_CLOSED | 11 | 16 | 27 |
| false_accept.QUARANTINE | 0 | 0 | 0 |
| false_accept.TARGETED_CERT | 0 | 0 | 0 |
| in_class_correct.KEEP_OLD | 0 | 0 | 0 |
| in_class_correct.FORCE | 12 | 12 | 24 |
| in_class_correct.FAIL_CLOSED | 12 | 12 | 24 |
| in_class_correct.QUARANTINE | 0 | 0 | 0 |
| in_class_correct.TARGETED_CERT | 12 | 12 | 24 |
| quarantine.KEEP_OLD | 0 | 0 | 0 |
| quarantine.FORCE | 12 | 8 | 20 |
| quarantine.FAIL_CLOSED | 13 | 8 | 21 |
| quarantine.QUARANTINE | 36 | 36 | 72 |
| quarantine.TARGETED_CERT | 24 | 24 | 48 |
| labels_mean.KEEP_OLD | 0.0 | 0.0 | 0.0 |
| labels_mean.FORCE | 64.0 | 64.0 | 64.0 |
| labels_mean.FAIL_CLOSED | 74.22222222222223 | 76.44444444444444 | 75.33333333333333 |
| labels_mean.QUARANTINE | 0.0 | 0.0 | 0.0 |
| labels_mean.TARGETED_CERT | 66.97222222222223 | 66.63888888888889 | 66.80555555555556 |

## Hypotheses

| hypothesis | verdict | detail |
|---|---|---|
| H1_keep_old_never_correct | SUPPORTED | KEEP_OLD is correct after an in-class drift in 0/12 episodes |
| H2_force_false_accepts | SUPPORTED | FORCE falsely accepts on one-row drift in 7/12 episodes |
| H3_random_audit_false_accepts | SUPPORTED | a 16-row random audit falsely accepts on one-row drift in 7/12 episodes |
| H4_certificate_gated_recovery | SUPPORTED | certificate-gated recovery has 0/24 false accepts on out-of-class drift and recovers 12/12 in-class episodes |
| H5_quarantine_safe_not_live | SUPPORTED | QUARANTINE has 0/36 false accepts and 0/12 in-class recoveries |
| H6_replication | SUPPORTED | replication repeats H1-H5: H1_keep_old_never_correct=SUPPORTED; H2_force_false_accepts=SUPPORTED; H3_random_audit_false_accepts=SUPPORTED; H4_certificate_gated_recovery=SUPPORTED; H5_quarantine_safe_not_live=SUPPORTED |
| H7_external_review | BLOCKED | no external reviewer; no third-party audit |

## Disclosure D1

The first engine pass passed the detected rows to every policy, so FORCE and FAIL_CLOSED were not the preregistered uniform policies; it also did not guarantee that one-/two-row drifts were out of class. That run is preserved as `E361_RUN_REPORT.v1.json` and is **not** a result. The engine was fixed before the sealed run: FORCE/FAIL_CLOSED use only the 64-row uniform sample (FAIL adds its 16-row audit), TARGETED_CERT uses detected+uniform, and drift rows are selected until the changed function is out of class. No hypothesis, threshold, salt, world, or design changed.

## Limits

- constructed exact-length DNF worlds; the certificate is the best-of-5 greedy hitting set
- the theorem holds for drifts whose changed rows are all reported in the alarm; a drift that changes rows after the alarm round is not modelled
- the sample and audit are uniform; an adversarial sample is not modelled
- the auditor is truthful and exact; per-label noise and coherent decoys are out of scope
- certificate audits cost candidate certificates; the candidate cap (8) can quarantine a recoverable rule
- labels are a design cost, not money or latency; one host; 0 model calls; $0 API
- engine source withheld; the standalone verifier recomputes policy outcomes and hypotheses from the rows
- external reviewer NOT OBTAINED; no third-party audit; not general intelligence
