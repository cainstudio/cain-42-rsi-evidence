# E361 — Final report: The Cost Curve of the Superorganism

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: COST_CURVE_SUPPORTED.** The colony is accurate at a small read budget; what does it cost?

| panel | 20 rows | 40 rows | 60 rows | 100 rows | single @100 |
|---|---|---|---|---|---|
| p3_m1 |14/16 |14/16 |14/16 |14/16 |0/16 | || p3_m2 |0/16 |0/16 |0/16 |0/16 |0/16 | || p5_m2 |15/16 |15/16 |15/16 |15/16 |0/16 | || p7_m3 |14/16 |14/16 |14/16 |14/16 |0/16 | |

## Hypotheses

| Hypothesis | Verdict | Detail |
|---|---|---|
| H1_colony_reaches_high_accuracy_at_40_rows | **SUPPORTED** | 3-of-5 with two colluders verifies >=12/16 at a 40-row budget |
| H2_2of3_reaches_high_accuracy_at_40_rows | **SUPPORTED** | 2-of-3 with one liar verifies >=10/16 at a 40-row budget |
| H3_single_stays_blind_at_100_rows | **SUPPORTED** | the single liar-reading arm verifies <=4/16 at the largest budget in every panel with a liar |
| H4_accuracy_is_monotone_in_budget | **SUPPORTED** | 3-of-5 with two colluders is monotone in budget (20 -> 40 -> 100) |
| H5_broken_panel_stays_blind | **SUPPORTED** | 2-of-3 with two colluders verifies <=2/16 at every budget |
| H6_replication | **SUPPORTED** | replication repeats H1, H2 and H5 at 8-episode scale |
| H7_external_review | **BLOCKED** | external review NOT OBTAINED |

## What the run shows

1. **The colony saturates early.** 3-of-5 with two colluders verifies **15/16**
   at a **20-row** budget and stays at **15/16** at 100 rows.
   2-of-3 with one liar verifies **14/16** at 20 rows; 4-of-7 with
   three colluders **14/16**.
2. **The single never catches up.** At 100 rows (up to 700 reads) it verifies **0/16** in every panel
   with a liar.
3. **The broken panel stays broken.** 2-of-3 with two colluders verifies
   **0/16** even at 100 rows: budget does not fix a lost quorum.
4. **Replication** repeats the direction.

## The practical reading

The superorganism's advantage is **not** that it is cheaper per read; it is that a small, fixed read
budget yields correctness where any budget on a single liar-reading agent yields none. For this
constructed domain the useful operating point is the smallest budget tested (20 rows), and spending
more rows does not improve a colony whose quorum is already honest.

## What this does not show

Constructed exact-DNF worlds; deterministic lie masks, not language models; colluders share one 20%
mask; the reference audit has the truth known; "rows" are a design cost, not money or latency. One
host, 0 model calls, engine source withheld, external reviewer **NOT OBTAINED**. AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL
