# E374-A — Final report: Source Diversity Repairs Partial Correlation (mechanism + negative)

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: NOT_SUPPORTED.** 192 episodes (2 panels × 4 source configurations × 24
worlds), 0 model calls. The data source has a 5% fault. The failover sees one or three sources:

- **A_ONLY** one source, 25% of the data fault (E373-A baseline).
- **ABC** one 25%-correlated source + two clean sources; majority clean.
- **ABC_SHARED** three sources all share the same 25%.
- **ABC_DISJOINT** three sources corrupt on disjoint quarters; majority clean.

| data panel | A_ONLY | ABC | ABC_SHARED | ABC_DISJOINT |
|---|---|---|---|---|
| p3_m2_ad | **2/24** | **21/24** | **4/24** | **19/24** |
| p5_m3_ad | **4/24** | **20/24** | **5/24** | **22/24** |

## Hypotheses

| Hypothesis | Verdict | Detail |
|---|---|---|
| H1_correlated_single_source_fails | **SUPPORTED** | a single 25%-correlated source verifies <=5/24 in both panels (E373-A baseline) |
| H2_source_majority_repairs | **SUPPORTED** | one correlated source plus two clean sources (majority clean) verifies >=18/24 with 0 false accepts |
| H3_correlated_majority_fails | **NOT_SUPPORTED** | three sources sharing the same fault verify <=4/24 in both panels |
| H4_disjoint_corruption_is_absorbed | **SUPPORTED** | three sources corrupt on disjoint quarters (majority clean) verify >=18/24 with 0 false accepts |
| H5_diversity_is_the_cause | **SUPPORTED** | the source majority gains >=10 episodes over the single correlated source in both panels |
| H6_replication | **NOT_SUPPORTED** | the replication salt repeats H2/H3 at >=9/12 or <=2/12 |
| H7_external_review | **BLOCKED** | external review NOT OBTAINED |

## The mechanism works

1. **A source majority repairs partial correlation.** One correlated source verifies
   **2/24** and
   **4/24**; adding two clean sources raises it to
   **21/24** and **20/24**
   — a gain of **+19**
   and **+16**
   episodes, with **0 false accepts**.
2. **Disjoint corruption is absorbed.** Three sources each corrupt on a different quarter still
   verify **19/24** and
   **22/24**: no row has two corrupt sources, so the
   majority is clean.
3. **A correlated majority is still fatal.** Three sources sharing the same fault verify
   **4/24** and
   **5/24**. Diversity of sources is what buys the
   repair, not the number of voters.

## Why the verdict is NOT_SUPPORTED

H1, H2, H4 and H5 are supported: the mechanism is real and large. The verdict is negative because:

- **H3 (correlated majority ≤4/24):** the p5 panel reached **5/24**,
  one over the gate (p3 was **4/24**).
- **H6 (replication):** the replication's p5 ABC_SHARED arm reached
  **4/12**, above the ≤2 gate.

Thus "a correlated majority fails" is observed (4 and 5 of 24) but missed the strict bound by one/two.
The negative is published unchanged. The next experiment is a powered replication of the mechanism.

## What this does not show

Constructed exact-DNF worlds; the data coalition is a deterministic designed policy, not a model; one
hash-selected 5% data fault; source correlation is 25% of those rows; the three sources are modelled by
their majority label, so per-source independence is assumed; the 80-row audit is uniform; no optimal
adversary is claimed. Rows are a design cost, not money or latency. One host, 0 model calls, engine
source withheld, external reviewer **NOT OBTAINED**.
