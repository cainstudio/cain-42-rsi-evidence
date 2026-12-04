# E354 — Final report: The Minimal Out-of-Class Drift Blind Spot

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: NOT_SUPPORTED.** E353 showed a certificate detects every in-class drift. E354
tests the smallest out-of-class change: the truth with exactly one input row flipped. That function is
not expressible in the two-literal-term grammar, and a certificate of m rows detects it only if it
contains that row.

| quantity | result |
|---|---|
| instances (2 salts x 6 worlds x 2 conditions) | **24** |
| declared class K=2 / K=3 | **6,232** / **219,144** rules |
| in-class detection | **24/24** at 1.0 |
| certificate rows (mean) | **6.75** |
| one-row out-of-class detection: mean / max | **0.0264** / **0.0742** |
| two-row out-of-class detection: mean / max | **0.0520** / **0.1432** |
| rows for 95% one-row detection (L95) | **244.0** |
| cost ratio L95 / certificate: mean / min / max | **39.64** / **12.84** / **48.80** |
| instances below 10% one-row detection | **24/24** |
| instances with ratio >= 20x | **23/24** |

## Hypotheses

| Hypothesis | Verdict | Detail |
|---|---|---|
| H1_in_class_still_complete | **SUPPORTED** | the certificate still detects every in-class drift in all 24 instances |
| H2_single_row_drift_is_mostly_blind | **SUPPORTED** | a one-row out-of-class drift is detected with probability m/256 < 0.10 in every instance |
| H3_two_row_drift_is_mostly_blind | **SUPPORTED** | a two-row out-of-class drift is detected with probability < 0.15 in every instance |
| H4_95pct_needs_the_whole_cube | **NOT_SUPPORTED** | 95% detection of a one-row drift needs at least 20x the certificate's rows in every instance |
| H5_no_certificate_advantage | **SUPPORTED** | the certificate's one-row detection equals a random lease of the same size in every instance |
| H6_replication | **SUPPORTED** | H1-H5 hold on the replication salt |
| H7_external_review | **BLOCKED** | external review NOT OBTAINED |

## What the run shows

1. **In-class completeness still holds** (24/24).
2. **The minimal out-of-class drift is nearly invisible.** A one-row flip is detected with probability
   **2.64%** on average (max 7.42%); a two-row flip
   with **5.20%** (max 14.32%).
3. **95% detection needs the whole cube.** The exact number is **244.0** rows — a mean of
   **39.64x** the certificate (max 48.80x).
4. **The certificate has no advantage here.** Its one-row detection equals a random lease of the same
   size in **all 24** instances: for a one-row difference, only the row itself carries information.
5. **The pre-registered 20x gate missed one instance.** The weakest certificate had 19 rows, so
   244/19 = **12.84x** < 20x. The verdict is **NOT_SUPPORTED** and is published as
   such; H1–H3 and H5 hold, H4 failed on that instance.

## What this does not show

Constructed exact-length DNF worlds; two exhaustive classes; the certificate is the best-of-5 greedy
hitting set; the one-row drift is a minimal out-of-class change; detection is an information-theoretic
probability for a uniformly placed m-row check, not a measured auditor acceptance rate. Rows are a
design cost, not money or latency. One host, 0 model calls, engine source withheld, external reviewer
**NOT OBTAINED**; the standalone verifier recomputes every summary and the verdict from the raw rows
(record-level).

## Evidence

The bundle carries the preregistration and freeze, both revealed salts, all 24 instances,
the row chain, the manifest and the standalone verifier. AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL
