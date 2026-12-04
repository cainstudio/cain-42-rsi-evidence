# E371-A — Final report: The Common-Mode Limit, Powered and Paired

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: COMMON_MODE_LIMIT_CONFIRMED.** 384 episodes (2 lost-quorum panels × 4 fault modes ×
24 worlds × 2 salts), 0 model calls. Fresh salts. One hash-selected common mask flips **every data
oracle and every anchor oracle** at 2%, 5% or 10% of rows.

| data panel | INDEP | COMMON_2 | COMMON_5 | COMMON_10 |
|---|---|---|---|---|
| p3_m2_ad | 41/48 | 3/48 | 0/48 | 0/48 |
| p5_m3_ad | 42/48 | 5/48 | 0/48 | 0/48 |

## Hypotheses

| Hypothesis | Verdict | Detail |
|---|---|---|
| H1_powered_baseline_repairs | **SUPPORTED** | the independent baseline repairs >=34/48 with 0 false accepts in both lost-quorum panels |
| H2_small_common_fault_hurts | **SUPPORTED** | a 2% common-mode fault reduces repair to <=24/48 in both lost-quorum panels |
| H3_common_fault_defeats | **SUPPORTED** | a 5% common-mode fault reduces repair to <=8/48 in both lost-quorum panels |
| H4_larger_fault_stays_defeated | **SUPPORTED** | a 10% common-mode fault reduces repair to <=4/48 in both lost-quorum panels |
| H5_paired_contrast_and_mechanism | **SUPPORTED** | within the same worlds, INDEP-only repairs >=24 and COMMON_5-only repairs <=2; under COMMON_5 attribution still finds the data colluders in >=24/48 |
| H6_replication | **SUPPORTED** | the replication salt repairs >=16/24 (INDEP) and <=4/24 (COMMON_5) in both panels |
| H7_external_review | **BLOCKED** | external review NOT OBTAINED |

## What the powered run shows

1. **The baseline is healthy at power.** INDEP **41/48** and
   **42/48**, 0 false accepts.
2. **A 2% common fault nearly erases the repair.** COMMON_2
   **3/48** and **5/48**.
3. **5% and 10% are total.** COMMON_5 **0/48 · 0/48**; COMMON_10 **0/48 · 0/48**.
4. **The paired contrast is the causal result.** In the same worlds, INDEP repairs and COMMON_5 does not
   in **41/48** and **42/48** episodes;
   COMMON_5 repairs and INDEP does not in **0/48** and
   **0/48**. The fault, not the world or the baseline, is the cause.
5. **Attribution is not the problem.** Under COMMON_5 attribution still finds the data colluders in
   **43/48** and
   **44/48** episodes. The surviving honest
   oracles are corrupted; removing liars cannot remove the fault.
6. **No false accepts** in any mode. The colony fails closed: the corrupted function is unlearnable in
   the declared class.
7. **Replication repeats the direction** (H6): the second salt repairs
   **20/24** and **21/24**
   at INDEP and **0/24** at COMMON_5 in both panels.

## What this does not show

Constructed exact-DNF worlds; the data coalition is a deterministic designed policy, not a model; one
hash-selected common mask flips both directions; the anchor is a 2-of-3 panel with one independent
liar; the 80-row audit and attribution sample are uniform; no optimal adversary is claimed. Rows are a
design cost, not money or latency. One host, 0 model calls, engine source withheld, external reviewer
**NOT OBTAINED**.

The result is the powered confirmation of E368-A's observed limit. It does not show that common-mode
faults are always undetectable — only that these stacked quorums do not detect or repair this one.
Independence must hold at every layer; a shared fault is not outvoted.
