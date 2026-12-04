# E353 — Final report: The Certificate as a Complete Drift Detector

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: CERTIFICATE_DRIFT_DETECTION_SUPPORTED.** A sound certificate excludes every wrong rule of the declared
class, so re-reading its m rows detects every in-class drift with probability 1. A lease that re-reads L
random rows catches a rule h only if it samples one of the |D(h)| differing rows. This run prices the
difference.

| quantity | result |
|---|---|
| instances (2 salts x 6 worlds x 2 conditions) | **24** |
| declared class K=2 / K=3 | **6,232** / **219,144** rules |
| certificates detecting every drift | **24/24** |
| certificate rows (mean) | **6.25** |
| hardest rule d_min: mean / min | **32.83** / **16** |
| random rows for 95% worst-case detection (L95): mean / min / max | **26.29** / **15** / **43** |
| cost ratio L95 / certificate: mean / min / max | **4.05** / **2.86** / **6.14** |
| random lease at the certificate's cost: mean / max worst-case detection | **0.539** / **0.659** |
| worst-case detection at 10 / 20 / 40 random rows | **0.707** / **0.890** / **0.980** |
| near-duplicate rules (|D| <= 40): mean; instances with >=50 | **79.8**; **12/24** |
| K=2 / K=3 mean cost ratio | **3.23** / **4.86** |

## Hypotheses

| Hypothesis | Verdict | Detail |
|---|---|---|
| H1_certificate_detects_every_drift | **SUPPORTED** | re-reading the certificate's rows detects every wrong rule of the declared class in all 24 instances |
| H2_random_lease_at_same_cost_is_weak | **SUPPORTED** | a random lease of the same number of rows has worst-case detection <=0.80 in every instance |
| H3_95pct_costs_at_least_twice | **SUPPORTED** | the random rows needed for 95% worst-case detection are at least 2x the certificate in every instance |
| H4_mean_cost_multiple | **SUPPORTED** | the mean 95% random-lease cost is at least 2.5x the certificate |
| H5_near_duplicates_are_common | **SUPPORTED** | in >=12/24 instances the class has >=50 rules differing on at most 40 rows |
| H6_replication | **SUPPORTED** | H1-H5 hold on the replication salt |
| H7_external_review | **BLOCKED** | external review NOT OBTAINED |

## What the run shows

1. **The certificate is a complete in-class drift detector.** Re-reading its **6.25**
   rows detects every one of the class's wrong rules in **24/24**
   instances — by soundness, not by sampling.
2. **A random lease of the same cost is weak.** At the certificate's row count, the worst-case detection
   is **53.9%** on average (max 65.9%).
3. **95% worst-case coverage costs a multiple.** The random rows needed are a mean of
   **26.3** (**4.05x** the certificate; range 2.86–6.14x).
4. **Near-duplicates are common.** The class has a mean of **79.8** rules that
   differ on at most 40 rows; **12/24** instances have at least 50
   of them. A short random lease almost never catches these.
5. **Replication** repeats H1–H5 on the second salt.

## The operational reading

A certificate is not only an audit of a claim; it is the **cheapest complete state check** for the
declared class. Re-reading its rows is an exact drift detector; a random lease needs several times the
rows and still has a worst case.

## What this does not show

Constructed exact-length DNF worlds; two exhaustive classes; the certificate is the best-of-5 greedy
hitting set; a random lease samples L distinct uniformly random rows; drift is a change to another rule
of the declared class (a drift outside the class is not modelled); detection probabilities are exact
hypergeometric quantities. Rows are a design cost, not money or latency. One host, 0 model calls, engine
source withheld, external reviewer **NOT OBTAINED**; the standalone verifier recomputes every summary
and the verdict from the raw rows (record-level).

## Evidence

The bundle carries the preregistration and freeze, both revealed salts, all 24 instances,
the row chain, the manifest and the standalone verifier. AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL
