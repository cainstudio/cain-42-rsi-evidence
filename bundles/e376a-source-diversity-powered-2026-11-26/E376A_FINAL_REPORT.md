# E376-A — Final report: Source Diversity, Powered (mechanism + negative)

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: NOT_SUPPORTED.** 384 episodes (2 panels × 4 source configurations × 48
worlds), 0 model calls, fresh salts. The data source has a 5% fault. The failover sees one or three
sources:

- **A_ONLY** one source, 25% of the data fault.
- **ABC** one 25%-correlated + two clean; majority clean.
- **ABC_SHARED** all three share the same 25%.
- **ABC_DISJOINT** each corrupt on a disjoint quarter.

| data panel | A_ONLY | ABC | ABC_SHARED | ABC_DISJOINT |
|---|---|---|---|---|
| p3_m2_ad | **14/48** | **39/48** | **13/48** | **43/48** |
| p5_m3_ad | **19/48** | **42/48** | **12/48** | **45/48** |

## Hypotheses

| Hypothesis | Verdict | Detail |
|---|---|---|
| H1_correlated_single_source_fails | **NOT_SUPPORTED** | a single 25%-correlated source verifies <=10/48 in both panels (E373-A baseline) |
| H2_source_majority_repairs | **SUPPORTED** | one correlated plus two clean sources verifies >=36/48 with 0 false accepts |
| H3_correlated_majority_fails | **NOT_SUPPORTED** | three sources sharing the same fault verify <=12/48 in both panels |
| H4_disjoint_corruption_is_absorbed | **SUPPORTED** | three sources corrupt on disjoint quarters verify >=36/48 with 0 false accepts |
| H5_diversity_is_the_cause | **NOT_SUPPORTED** | the source majority gains >=24 episodes over the single correlated source in both panels |
| H6_replication | **NOT_SUPPORTED** | the replication salt repeats H2/H3 at >=18/24 or <=6/24 |
| H7_external_review | **BLOCKED** | external review NOT OBTAINED |

## The mechanism is real

1. **The source majority repairs.** A_ONLY **14/48** and
   **19/48** → ABC
   **39/48** and **42/48**
   (+25/+23), with **0 false accepts**.
2. **Disjoint corruption is absorbed:** ABC_DISJOINT **43/48**
   and **45/48**.
3. **A correlated majority is degraded but not zero:** ABC_SHARED
   **13/48** and
   **12/48**. At power, the 25%-correlated single source
   is **less fatal** than the 24-world estimate (14–19/48, not 2–4/24): the correlation cliff is real but
   its height depends on the sample.

## Why the verdict is NOT_SUPPORTED

H2 (majority repairs) and H4 (disjoint absorbed) are supported; the mechanism is large and clean. The
verdict is negative because the powered thresholds were missed:

- **H1:** A_ONLY reached **14/48** and
  **19/48**, above the ≤10 gate.
- **H3:** ABC_SHARED reached **13/48** on p3, above the
  ≤12 gate (p5 was **12/48**).
- **H5:** the gain was +25 on p3 but +23 on p5, below the +24 gate on p5.
- **H6:** the replication missed one of its bounds.

The negative is published unchanged. The next experiment should state the tolerance in terms of effect
sizes and confidence intervals rather than fixed episode counts.

## What this does not show

Constructed exact-DNF worlds; the data coalition is a deterministic designed policy, not a model; one
hash-selected 5% data fault; source correlation is 25% of those rows; the sources are modelled by their
majority label; the 80-row audit is uniform; no optimal adversary is claimed. Rows are a design cost,
not money or latency. One host, 0 model calls, engine source withheld, external reviewer **NOT OBTAINED**.
