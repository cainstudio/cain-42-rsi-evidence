# E367 — Final report: The Fallible Anchor Quorum

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: FALLIBLE_ANCHOR_QUORUM_SUPPORTED.** 72 episodes (3 data panels × 24 worlds), 5 anchor modes per
episode = 360 repair decisions, 0 model calls. The data panels are the two lost quorums from E363-A
plus an honest control. The repair anchor is itself a colony: A1 one truthful anchor; A3_1 2-of-3 with
one independent liar; A3_2 2-of-3 with two colluders; A5_2 3-of-5 with two colluders; A5_3 3-of-5 with
three colluders.

| data panel | colony | A1 | A3_1 | A3_2 | A5_2 | A5_3 |
|---|---|---|---|---|---|---|
| honest3 | 21/24 | 21/24 | 21/24 | 0/24 | 21/24 | 0/24 |
| p3_m2_ad | 0/24 | 21/24 | 23/24 | 0/24 | 23/24 | 0/24 |
| p5_m3_ad | 0/24 | 21/24 | 19/24 | 0/24 | 22/24 | 0/24 |

## Hypotheses

| Hypothesis | Verdict | Detail |
|---|---|---|
| H1_truthful_anchor_repairs | **SUPPORTED** | the single truthful anchor (E363-A baseline) verifies >=18/24 with 0 false accepts in both lost-quorum panels |
| H2_one_anchor_liar_is_outvoted | **SUPPORTED** | a 2-of-3 anchor with one independent liar still repairs >=18/24 with 0 false accepts |
| H3_two_anchor_colluders_break | **SUPPORTED** | a 2-of-3 anchor with two colluders fails to repair (<=4/24) in both lost-quorum panels |
| H4_3of5_anchor_absorbs_two | **SUPPORTED** | a 3-of-5 anchor with two colluders still repairs >=18/24 with 0 false accepts |
| H5_3of5_anchor_breaks_at_three | **SUPPORTED** | a 3-of-5 anchor with three colluders fails to repair (<=4/24) in both lost-quorum panels |
| H6_cost | **SUPPORTED** | the working anchor modes use <=60 anchor reads and <=8x the colony's labels in the lost-quorum panels |
| H7_replication | **SUPPORTED** | the replication salt repeats H1-H3 at >=9/12 or <=2/12 |
| H8_external_review | **BLOCKED** | external review NOT OBTAINED |

## What the run shows

1. **The repair layer obeys the same Byzantine law.** A truthful anchor repairs **21/24**
   and **21/24**. A 2-of-3 anchor with one independent liar repairs
   **23/24** and **19/24** — the honest
   majority outvotes the liar. A 3-of-5 anchor with two colluders repairs
   **23/24** and **22/24**.
2. **A lost anchor quorum cannot repair.** 2-of-3 with two colluders: **0/24** and **0/24**. 3-of-5 with
   three: **0/24** and **0/24**. The same counting boundary — n > 2m — appears one level up.
3. **The failure is liveness, not soundness.** Across all 360 repair decisions there were **0 false
   accepts**. The corrupt anchor majority lies on 20% of the audit rows, so correct claims fail the
   audit and the colony fails closed. Attribution still identified the exact data colluders in
   20/24 and 18/24
   episodes under A3_2; the *audit* was the broken layer, not the attribution.
4. **Cost grows with the anchor panel, not with its corruption.** A1 **249.67 /
   374.08** labels; A3_1 **418.58 /
   540.58**; A5_2 **587.29 /
   707.92** against the colony's
   **88.5 / 150.62** (2.8×/2.5×,
   4.7×/3.6×, 6.6×/4.7×). Anchor reads stay at **20.42** at most.
5. **Replication repeats the direction** (H7): A1 **11/12** and
   **10/12**; A3_1 **11/12** and
   **10/12**; A3_2 **0/12** and **0/12**.

## What this does not show

Constructed exact-DNF worlds; the data coalition is a deterministic designed policy, not a model; the
anchor liars share one static 20% mask, independent of the data coalition; the anchor majority is the
reference; the 80-row audit and attribution sample are uniform; no optimal adversary is claimed. Rows
are a design cost, not money or latency. One host, 0 model calls, engine source withheld, external
reviewer **NOT OBTAINED**.

The concurrent E363 study varied the *post-claim* audit and found that two colluding auditors destroy
liveness; E367 finds the same at the *repair anchor*. Correctness is conditional on an independent
majority at every layer: data, anchor, and audit.
