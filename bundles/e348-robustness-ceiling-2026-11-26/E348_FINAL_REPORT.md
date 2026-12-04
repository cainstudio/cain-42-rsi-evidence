# E348 — Final report: The Robustness Ceiling of Class Certificates

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: NOT_SUPPORTED.** E346 proved the exact minimum class certificate. E348 asks
what that minimum buys under a noisy verifier: for a wrong rule the certificate has a margin (the
number of its differing rows inside the certificate), and a per-row-noise auditor detects it with
probability 1-(1-eps)^margin. The class itself caps the margin at the smallest |D(h)| of any wrong rule.

| quantity | result |
|---|---|
| instances (2 salts x 6 worlds x 2 conditions) | **24** |
| declared class K=2 / K=3 | **6,232** / **219,144** rules |
| minimum certificates with smallest margin 1 | **24/24** |
| mean minimum-certificate rows | **6.83** |
| class ceiling: mean / min / max | **30.33** / **16** / **48** |
| K=2 / K=3 mean ceiling | **41.33** / **19.33** |
| extra rows to margin 2: mean / max | **6.62** / **15** |
| extra rows to margin 4: mean / max | **19.38** / **36** |
| extra rows to margin 8 (mean) | **45.79** |
| extra rows to the class ceiling: mean | **167.08** |
| ceilings actually reached | **24/24** |
| random extra rows still leaving margin 1 | **24/24** |
| hardest-decoy detection of MIN at 1% / 5% / 10% noise | **1.0%** / **5.0%** / **10.0%** |
| hardest-decoy detection at the ceiling, 5% noise: mean / max | **74.6%** / **91.5%** |

## Hypotheses

| Hypothesis | Verdict | Detail |
|---|---|---|
| H1_minimum_is_fragile | **SUPPORTED** | the minimum certificate has smallest margin 1 in >=20/24 instances (detection of the hardest decoy equals eps) |
| H2_margin_two_is_cheap | **NOT_SUPPORTED** | raising the smallest margin to 2 succeeds and costs <=12 extra rows in every instance |
| H3_margin_four_is_moderate | **NOT_SUPPORTED** | raising the smallest margin to 4 succeeds and costs <=30 extra rows in every instance |
| H4_class_ceiling_caps_detection | **NOT_SUPPORTED** | the class ceiling is <45 in every instance, so no certificate can reach 90% hardest-decoy detection at 5% row noise |
| H5_structure_beats_random | **SUPPORTED** | adding the same number of random rows leaves the smallest margin at 1 in >=20/24 instances |
| H6_replication | **NOT_SUPPORTED** | H1-H5 hold on the replication salt |
| H7_external_review | **BLOCKED** | external review NOT OBTAINED |

## What the run shows

1. **The minimum certificate is maximally fragile.** Every one of the 24 minimum
   certificates has smallest margin **1**: the hardest decoy is caught with probability equal to the
   row-noise rate (1%, 5% or 10%), not near certainty.
2. **Robustness costs rows, roughly linearly.** Doubling the margin to 2 costs a mean of
   **6.62** extra rows, margin 4 costs **19.38**, margin 8
   costs **45.79**, and reaching the class ceiling costs
   **167.08** — about 25x the minimum certificate.
3. **Structure beats volume.** Adding the same number of random rows leaves the smallest margin at 1 in
   **24/24** instances; only chosen rows raise the margin.
4. **The class sets the ceiling, and it is class-specific.** The mean ceiling is
   **41.33** for K=2 and **19.33** for K=3 (range
   16–48). At 5% row noise the ceiling certificate reaches
   **74.6%** on average and at most **91.5%**.
5. **The preregistered caps were too strict.** H2 (≤12 rows to margin 2) missed on
   7.33-mean instances and a maximum of
   15; H3 (≤30 rows to margin 4) missed at a maximum of 36; H4
   (ceiling <45 in every instance) missed because the K=2 ceiling reaches 48. The
   verdict is **NOT_SUPPORTED** and is published as such. The direction — fragile minimum, cheap
   margin 2, expensive high-probability robustness, class-capped detection — holds.

## Exploratory reading (not gated)

The measured robustness curve is: margin 1 → 2 costs about **6.6** rows, 2 → 4 about **12.8**, 4 → 8
about **26.4**, and 8 → the ceiling about **121** more. A 90% detection guarantee against the hardest
decoy costs at least 45 rows of margin (about 7x the minimum) and is impossible for the K=3 class,
whose ceiling is 16–24 (max 56–71% detection at 5% noise). For K=2 the ceiling reaches 48, so 90% is
reachable at roughly 48+ rows — about 10x the minimum. This is an exploratory reading of the sealed
rows, not a preregistered claim.

## What this does not show

Constructed exact-length DNF worlds; two exhaustive classes; the minimum certificate is the best-of-5
greedy hitting set (E346 showed it is close to the exact optimum but this run does not re-solve the
ILP); detection assumes independent per-row read noise and a decoy known to the auditor; correlated or
adversarial read errors are not tested. Augmentation is greedy and is not claimed minimum-cost. Rows are
a design cost, not money or latency. One host, 0 model calls, engine source withheld, external reviewer
**NOT OBTAINED**; the standalone verifier recomputes every summary and the verdict from the raw rows
(record-level).

## Evidence

The bundle carries the preregistration and freeze, both revealed salts, all 24 instances
with margin histograms and augmentation traces, the row chain, the manifest and the standalone
verifier. AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL
