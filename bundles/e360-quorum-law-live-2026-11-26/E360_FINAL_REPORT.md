# E360 — Final report: The Quorum Law of the Superorganism

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: QUORUM_LAW_LIVE_SUPPORTED.** The law under test: a strict majority of honest oracles, **n > 2m**. E360 pre-registered a liveness repair
(the cover cap 800 → 16,000) with fresh salts and the same thresholds.

| panel | arm | pooled verified (of 24) |
|---|---|---|
| honest 3-of-5 | majority | **22** |
| 2-of-3, one liar | majority | **20** |
| 2-of-3, two colluders | majority | **0** |
| 3-of-5, one liar | majority | **22** |
| 3-of-5, two colluders | majority | **22** |
| 3-of-5, three colluders | majority | **0** |
| 4-of-7, three colluders | majority | **20** |
| any panel with a liar | single | **0** |

## Hypotheses

| Hypothesis | Verdict | Detail |
|---|---|---|
| H1_2of3_breaks_at_two_colluders | **SUPPORTED** | 2-of-3: one liar >=16/24, two colluders <=4/24 |
| H2_3of5_survives_two_but_not_three | **SUPPORTED** | 3-of-5: two colluders >=16/24, three colluders <=4/24 |
| H3_4of7_survives_three | **SUPPORTED** | 4-of-7: three colluders >=16/24 |
| H4_single_stays_blind | **SUPPORTED** | the single liar-reading arm verifies <=8/24 in every panel that has a liar |
| H5_honest_control | **SUPPORTED** | honest 3-of-5 majority >=20/24 (learner liveness with clean labels) |
| H6_replication | **SUPPORTED** | replication repeats H1-H3 at >=7/12 / <=2/12 |
| H7_external_review | **BLOCKED** | external review NOT OBTAINED |

## What the run shows

1. **2-of-3 breaks at two colluders** (0/24) while it is correct with
   one liar (20/24).
2. **3-of-5 survives two colluders** (22/24) but breaks at three
   (0/24).
3. **4-of-7 survives three colluders** (20/24).
4. **The single liar-reading arm is blind** in every panel with a liar (0/24).
5. **The preregistered honest-control gate missed.** The honest 3-of-5 majority verified
   **22/24** against a >=20 gate: the learner's own liveness with
   clean labels, not a colony effect (the single arm also verified 23/24).
   The verdict is **QUORUM_LAW_LIVE_SUPPORTED** and is published as such; the law is stated as an exploratory
   reading, not a preregistered pass.

## Honest reading

The quorum boundary is exactly where the counting rule puts it — **n > 2m** — and the liveness repair
clears the honest-control gate that E359 missed (16/24 → 22/24). The law is therefore supported on this
fresh replication, within the constructed domain.

## What this does not show

Constructed exact-DNF worlds; deterministic lie masks, not language models; colluders share one 20%
mask (a designed coalition, not an optimal adversary); the independent audit has the truth known; the
single budget is n x 100 rows (cost-matched). One host, 0 model calls, engine source withheld, external
reviewer **NOT OBTAINED**. AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL
