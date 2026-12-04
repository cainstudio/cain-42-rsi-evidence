# E362 — Final report: Targeted Collusion under the Quorum Law

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: TARGETED_QUORUM_SUPPORTED.** E360 used a random 20% liar. E362 uses the harder adversary: colluders lie on the **boundary rows** (rows one feature flip from a satisfying row), the rows that matter for identification.

| panel | majority verified | single verified |
|---|---|---|
| honest5 | **20/24** | **22/24** |
| p3_m1_r | **23/24** | **0/24** |
| p3_m1_t | **18/24** | **0/24** |
| p3_m2_t | **0/24** | **0/24** |
| p5_m2_r | **23/24** | **0/24** |
| p5_m2_t | **21/24** | **0/24** |
| p5_m3_t | **0/24** | **0/24** |

## Hypotheses

| Hypothesis | Verdict | Detail |
|---|---|---|
| H1_3of5_survives_two_targeted | **SUPPORTED** | 3-of-5 with two targeted colluders verifies >=16/24 |
| H2_2of3_survives_one_targeted | **SUPPORTED** | 2-of-3 with one targeted liar verifies >=16/24 |
| H3_2of3_breaks_at_two_targeted | **SUPPORTED** | 2-of-3 with two targeted colluders verifies <=4/24 |
| H4_3of5_breaks_at_three_targeted | **SUPPORTED** | 3-of-5 with three targeted colluders verifies <=4/24 |
| H5_single_stays_blind | **SUPPORTED** | the single liar-reading arm verifies <=8/24 in every panel with a liar |
| H6_replication | **SUPPORTED** | replication repeats H1-H4 at >=7/12 / <=2/12 |
| H7_external_review | **BLOCKED** | external review NOT OBTAINED |

## What the run shows

1. **The targeted liar is harder, not fatal.** 2-of-3 with one targeted liar falls from
   **23/24** (random liar) to **18/24** — still
   far above the single (0/24).
2. **The 3-of-5 colony absorbs two targeted colluders:** **21/24** (random:
   23/24).
3. **The law's failures stay failures:** 2-of-3 with two targeted colluders **0/24**,
   3-of-5 with three **0/24** — budget and targeting do not fix a lost quorum.
4. **The single is blind** in every panel with a liar.
5. **Honest control** 20/24; replication repeats the direction.

## What this does not show

Constructed exact-DNF worlds; deterministic lie masks, not language models; a designed boundary-row coalition,
not an optimal adversary; the reference audit has the truth known; the single budget is n × 100 rows. One
host, 0 model calls, engine source withheld, external reviewer **NOT OBTAINED**. AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL
