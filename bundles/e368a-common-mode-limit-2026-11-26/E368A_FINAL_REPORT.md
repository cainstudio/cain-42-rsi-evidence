# E368-A — Final report: The Common-Mode Limit (negative result)

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: NOT_SUPPORTED.** 192 episodes (2 lost-quorum data panels × 4 fault modes ×
24 worlds), 0 model calls. One hash-selected common mask flips **every data oracle and every anchor
oracle** on 2%, 5% or 10% of rows; the anchor is a working 2-of-3 panel with one independent liar.

| data panel | INDEP | COMMON_2 | COMMON_5 | COMMON_10 |
|---|---|---|---|---|
| p3_m2_ad | 17/24 | 0/24 | 0/24 | 0/24 |
| p5_m3_ad | 20/24 | 2/24 | 0/24 | 0/24 |

## Hypotheses

| Hypothesis | Verdict | Detail |
|---|---|---|
| H1_independent_baseline_repairs | **NOT_SUPPORTED** | the E367 A3_1 baseline repairs >=18/24 with 0 false accepts in both lost-quorum panels |
| H2_small_common_fault_hurts | **SUPPORTED** | a 2% common-mode fault reduces repair to <=12/24 in both lost-quorum panels |
| H3_common_fault_defeats | **SUPPORTED** | a 5% common-mode fault reduces repair to <=4/24 in both lost-quorum panels |
| H4_larger_fault_stays_defeated | **SUPPORTED** | a 10% common-mode fault reduces repair to <=2/24 in both lost-quorum panels |
| H5_attribution_is_not_the_problem | **NOT_SUPPORTED** | under a 5% common fault attribution still identifies the data colluders in >=18/24, yet repair fails <=4/24: the surviving honest oracles are corrupted |
| H6_replication | **NOT_SUPPORTED** | the replication salt repeats H1 and H3 at >=9/12 or <=2/12 |
| H7_external_review | **BLOCKED** | external review NOT OBTAINED |

## The limit is real

1. **A 2% common-mode fault collapses the repair.** INDEP **17/24**
   and **20/24**; COMMON_2 **0/24**
   and **2/24**.
2. **5% and 10% are total.** COMMON_5 **0/24 · 0/24**; COMMON_10 **0/24 · 0/24**.
3. **No false accepts** in any mode. The colony fails closed: a common fault makes the corrupted
   function unlearnable in the declared class, so the learner claims nothing or the audit rejects it.
4. **Attribution is not the problem.** Under COMMON_5 attribution still identifies the data colluders
   in **16/24** and
   **21/24** episodes; the surviving honest
   oracles are themselves corrupted by the common fault. Removing the liars cannot remove the fault.

## Why the verdict is NOT_SUPPORTED

H2, H3 and H4 are supported: the common-mode limit is observed, and it is severe. The verdict is
negative because three preregistered gates were missed:

- **H1:** the independent baseline repaired **17/24** on the
  first panel, one short of the 18/24 gate (the second panel reached
  **20/24**). The A3_1 baseline is noisy on fresh salts.
- **H5:** attribution under COMMON_5 was
  **16/24** on the first panel, below the 18/24
  gate, although the second reached **21/24**.
- **H6:** the replication salt repaired **8/12** on the first
  panel, one short of the 9/12 gate (the second reached
  **10/12**).

The negative is published unchanged. The next experiment is a powered replication with more worlds and
fresh salts, not a relabelled verdict.

## What this does not show

Constructed exact-DNF worlds; the data coalition is a deterministic designed policy, not a model; one
hash-selected common mask flips both directions, not a general correlated-noise model; the anchor is a
2-of-3 panel with one independent liar; the 80-row audit and attribution sample are uniform; rows are a
design cost, not money or latency; one host; 0 model calls; engine source withheld; external reviewer
**NOT OBTAINED**. The result does not show that common-mode faults are always undetectable — only that
these stacked quorums do not detect or repair this one.
