# E372-A — Final report: Source Independence vs the World

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: SOURCE_INDEPENDENCE_SUPPORTED_WORLD_OUT_OF_SCOPE.** 192 episodes (2 lost-quorum panels × 4 fault modes ×
24 worlds), 0 model calls. The mechanism is **FAILOVER**: run the data colony; if its claim fails the
anchor audit, re-identify from the **independent anchor source** and audit again.

| data panel | NONE | SOURCE_5 | WORLD_5 | ANCHOR_SOURCE_5 |
|---|---|---|---|---|
| p3_m2_ad | 0 → **23**/24 | 0 → **21**/24 | 0 → **0**/24 | 0 → **0**/24 |
| p5_m3_ad | 0 → **23**/24 | 0 → **20**/24 | 0 → **0**/24 | 0 → **0**/24 |

Cells are base → failover verified out of 24.

## Hypotheses

| Hypothesis | Verdict | Detail |
|---|---|---|
| H1_clean_failover_works | **SUPPORTED** | with clean data and a clean anchor, failover verifies >=18/24 with 0 false accepts in both panels |
| H2_source_independence_buys_the_repair | **SUPPORTED** | when only the data source is corrupted, failover to a clean independent anchor verifies >=18/24 with 0 false accepts |
| H3_world_fault_is_out_of_scope | **SUPPORTED** | a world-level 5% fault is seen by the anchor too; failover verifies <=4/24 in both panels |
| H4_corrupt_anchor_cannot_fail_over | **SUPPORTED** | a corrupted anchor cannot be the failover; it verifies <=4/24 in both panels |
| H5_the_switch_is_the_cause | **SUPPORTED** | under a source-specific fault the data claim verifies <=4/24, while failover verifies >=18/24 |
| H6_replication | **SUPPORTED** | the replication salt repeats H1, H2 and H3 at >=9/12 or <=2/12 |
| H7_external_review | **BLOCKED** | external review NOT OBTAINED |

## What the run shows

1. **An independent source buys the repair.** With clean data and anchor, failover verifies
   **23/24** and **23/24**.
2. **A source-specific fault is repairable.** When only the data source is corrupted on 5% of rows,
   the data claim verifies **0/24** and
   **0/24**, but failover to the clean anchor verifies
   **21/24** and
   **20/24** — **0 false accepts**.
3. **A world fault is out of scope.** When the world itself flips 5% of rows, both sources see it;
   failover verifies **0/24** and
   **0/24**. No source can fail over to a clean world.
4. **A corrupted anchor cannot fail over.** When only the anchor source is corrupted, failover verifies
   **0/24** and
   **0/24**. There is nothing clean to switch to.
5. **The switch is the cause** (H5): under SOURCE_5 the data claim is 0/24 and the failover is
   21/24 and 20/24. 0 false accepts in every mode.

## What this does not show

Constructed exact-DNF worlds; the data coalition is a deterministic designed policy, not a model; one
hash-selected 5% mask; the failover anchor is a 3-oracle source whose own independence is assumed, not
proven; the 80-row audit is uniform; no optimal adversary is claimed. Rows are a design cost, not
money or latency. One host, 0 model calls, engine source withheld, external reviewer **NOT OBTAINED**.

The concurrent E372 study proves that a common-mode channel is **unidentifiable from labels alone**;
E372-A agrees and draws the boundary: an **independent source** repairs a source-specific fault, but a
fault in the world is not a label problem and cannot be failed over. Independence is a property of the
source, not of the voter.
