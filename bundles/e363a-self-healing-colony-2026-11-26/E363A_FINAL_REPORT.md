# E363-A — Final report: The Self-Healing Colony

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: SELF_HEALING_COLONY_SUPPORTED.** 120 episodes (5 panels × 12 worlds × 2 salts), 480 arm
decisions, 0 model calls. The adversary is **adaptive**: the m colluders withhold their lies until
the learner has 2..32 surviving exact covers and then answer with the label that keeps the larger half
of those covers alive.

| panel | majority | REPAIR | single | REPAIR_SHARED |
|---|---|---|---|---|
| honest3 | 20/24 | 20/24 | 24/24 | 0/24 |
| p3_m1_ad | 22/24 | 19/24 | 0/24 | 0/24 |
| p3_m2_ad | 0/24 | 22/24 | 0/24 | 0/24 |
| p5_m2_ad | 23/24 | 21/24 | 0/24 | 0/24 |
| p5_m3_ad | 0/24 | 22/24 | 0/24 | 0/24 |

## Hypotheses

| Hypothesis | Verdict | Detail |
|---|---|---|
| H1_quorum_absorbs_adaptivity | **SUPPORTED** | 2-of-3 one adaptive liar and 3-of-5 two adaptive colluders each verify >=18/24 with 0 false accepts |
| H2_majority_labels_are_exact | **SUPPORTED** | under 2-of-3 with one liar the majority label is the truth on every queried row (0 errors) |
| H3_lost_quorum_breaks | **SUPPORTED** | 2-of-3 two adaptive colluders and 3-of-5 three adaptive colluders each verify <=4/24 |
| H4_repair_restores_lost_quorum | **SUPPORTED** | REPAIR verifies >=18/24 with 0 false accepts in both lost-quorum panels |
| H5_repair_is_cheap | **SUPPORTED** | REPAIR uses <=20 anchor queries and <=3x the colony's labels in the lost-quorum panels |
| H6_shared_anchor_inverts_attribution | **SUPPORTED** | a captured anchor quarantines the honest oracle(s) in >=18/24 lost-quorum episodes and verifies <=4/24 (the limit) |
| H7_replication | **SUPPORTED** | the replication salt repeats H1, H3 and H4 at >=9/12 or <=2/12 |
| H8_external_review | **BLOCKED** | external review NOT OBTAINED |

## What the run shows

1. **The quorum absorbs adaptivity, exactly as the majority theorem says.** Under 2-of-3 with one
   adaptive liar the colony verifies **22/24**; under 3-of-5 with two
   adaptive colluders **23/24**; **0 false accepts** in both. In the
   2-of-3 panel the majority label is the truth on **every** queried row (0 label errors), so the
   adaptive liar's choices are invisible to the colony.
2. **A lost quorum is still lost.** 2-of-3 with two adaptive colluders verifies
   **0/24**; 3-of-5 with three verifies
   **0/24**.
3. **A small independent anchor heals it.** REPAIR verifies **22/24**
   and **22/24** with **0 false accepts**, using a mean of
   **3.75 / 3.83**
   anchor queries and **246.67 / 373.67**
   labels against the colony's **90.0 / 150.0**
   (2.7× / 2.5×). Attribution identifies the exact colluder set in
   **23/24** and **24/24**
   episodes.
4. **The anchor is the new dependency.** When the anchor repeats the coalition's observed lies,
   attribution inverts: it quarantines the honest oracle(s) in
   **23/24** and
   **24/24** lost-quorum episodes and verifies
   **0/24**. The repair is only as independent as its anchor.
5. **The cost-matched single is blind under a liar** (0/24 in every panel with one) but is the best
   arm under a fully honest panel (**24/24** vs the colony's
   **20/24**): with no lies, more distinct rows beats more reads per
   row. A colony is insurance, not a free accuracy gain.
6. **Replication repeats the direction** (H7): the second salt gives
   11/12 and 12/12 in the hold
   panels, 0/12 and 0/12 in
   the lost panels, and 12/12 and 12/12
   after repair.

## What this does not show

Constructed exact-DNF worlds; the adversary is a deterministic designed policy, not a language model;
the coalition shares one policy and sees the learner's surviving cover set; the anchor is truthful by
construction in REPAIR and repeats the coalition's observed lies in REPAIR_SHARED; the 80-row audit and
the attribution sample are uniform; no optimal adversary is claimed. Rows are a design cost, not money
or latency. One host, 0 model calls, engine source withheld, external reviewer **NOT OBTAINED**.

The concurrent E363 study varies the audit's own quorum and finds that two colluding auditors destroy
liveness, not soundness; E363-A's shared-anchor arm agrees and adds the attribution-level failure.
Correctness remains conditional on an independent audit majority.
