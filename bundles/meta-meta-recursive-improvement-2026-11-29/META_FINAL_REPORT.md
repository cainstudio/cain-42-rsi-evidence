# META-1 — meta-recursive improvement: does the research process improve the research process?

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict: `META_RECURSIVE_IMPROVEMENT_PARTIAL`** — 8 of 11 gated hypotheses supported.

## What was run

Three independent lineages, each with its own committed salt, its own meta-dev campaign and its own signed hash-chained research record. Each lineage runs five generations in order; every generation's policy is selected from a candidate set generated from the lineage's own measured record, then scored on a campaign salt derived from the lineage salt and never seen by the search. Six families: two that a single mechanism already solves (PARITY3, P5), three whose truth is a parity component XOR a non-parity component (NPAR, PPAR, NMAJ), and one with no parity component at all (DNF2). Totals: **6 eval worlds per family per generation per lineage**, **123.64 s**, **0 model calls**, **$0**.

The composed capability is a *residual pipeline*: stage 1 predicts what it can, the labels are residualised (`r = y XOR p1`), stage 2 is fitted on the residual, and the prediction is `p1 XOR p2`. No single mechanism in the library clears 0.80 dev on NPAR/PPAR/NMAJ; the pipeline reaches 1.000.

## Result

| lineage | policy | sealed accuracy | fit cost / world | marginal (eval+search) |
|---|---|---|---|---|
| L0 | G0_inherited | 0.7356 | 4.00 | 72.0 |
| L0 | G1_atomic | 0.8308 | 9.00 | 270.0 |
| L0 | G2_pipeline | 0.9322 | 2.67 | 80.0 |
| L0 | G3_conditional | 0.9717 | 2.33 | 69.0 |
| L0 | G4_ordered | 0.9678 | 2.44 | 107.0 |
| L1 | G0_inherited | 0.7194 | 4.00 | 72.0 |
| L1 | G1_atomic | 0.8494 | 9.00 | 270.0 |
| L1 | G2_pipeline | 0.9325 | 2.67 | 80.0 |
| L1 | G3_conditional | 0.9697 | 2.33 | 69.0 |
| L1 | G4_ordered | 0.9661 | 3.11 | 149.0 |
| L2 | G0_inherited | 0.7256 | 4.00 | 72.0 |
| L2 | G1_atomic | 0.8594 | 9.00 | 270.0 |
| L2 | G2_pipeline | 0.9228 | 2.67 | 80.0 |
| L2 | G3_conditional | 0.9683 | 2.33 | 69.0 |
| L2 | G4_ordered | 0.9644 | 2.33 | 105.0 |

### Per family (sealed accuracy)

| lineage | generation | PARITY3 | P5 | NPAR | PPAR | NMAJ | DNF2 |
|---|---|---|---|---|---|---|---|
| L0 | G0_inherited | 1.000 | 0.530 | 0.745 | 0.753 | 0.500 | 0.885 |
| L0 | G1_atomic | 1.000 | 1.000 | 0.707 | 0.752 | 0.728 | 0.798 |
| L0 | G2_pipeline | 1.000 | 1.000 | 1.000 | 1.000 | 0.777 | 0.817 |
| L0 | G3_conditional | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 0.830 |
| L0 | G4_ordered | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 0.807 |
| L1 | G0_inherited | 1.000 | 0.533 | 0.733 | 0.728 | 0.493 | 0.828 |
| L1 | G1_atomic | 1.000 | 1.000 | 0.770 | 0.770 | 0.728 | 0.828 |
| L1 | G2_pipeline | 1.000 | 1.000 | 1.000 | 1.000 | 0.775 | 0.820 |
| L1 | G3_conditional | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 0.818 |
| L1 | G4_ordered | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 0.797 |
| L2 | G0_inherited | 1.000 | 0.528 | 0.740 | 0.698 | 0.525 | 0.862 |
| L2 | G1_atomic | 1.000 | 1.000 | 0.747 | 0.770 | 0.748 | 0.892 |
| L2 | G2_pipeline | 1.000 | 1.000 | 1.000 | 1.000 | 0.737 | 0.800 |
| L2 | G3_conditional | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 0.810 |
| L2 | G4_ordered | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 0.787 |

## The three levels, measured

**Level 1 — cognitive improvement.** SUPPORTED. The inherited research process (evaluate every mechanism, keep the best) raises accuracy from 0.7194–0.7356 to 0.8308–0.8594.

**Level 2 — the research process improves.** SUPPORTED. Expanding the candidate space to residual compositions lifts the composed families from 0.707–0.770 to **1.000**, while the fit cost per world falls from 9.00 to 2.67.

**Level 3 — the improved research process is improved again.** SUPPORTED (3 of 3 lineages). The error-driven fallback (run the measured best single mechanism; if it does not clear the bar, compose and keep the higher dev) recovers the NMAJ family, where the fixed pipeline's stage-2 cannot represent a 3-bit majority. It gains +0.0394 (L0), +0.0372 (L1), +0.0456 (L2) sealed accuracy at 0.86× (L0), 0.86× (L1), 0.86× (L2) marginal cost.

**Compounding — a second application of the same mechanism.** NOT_SUPPORTED. The re-application (G4) does not improve on G3 at lower cost; on two lineages it costs more for the same or less accuracy. **The campaign plateaus after one meta-step.** That negative is the result and is not re-interpreted.

## The control that matters

A hand-written constant — `WALSH → TREE2`, never chosen by measurement — scores 0.9183 (L0), 0.9225 (L1), 0.9242 (L2). The process-selected policy scores 0.9717 (L0), 0.9697 (L1), 0.9683 (L2), a gain of 0.0442–0.0533. The difference is the NMAJ family: the constant's stage-2 cannot represent a majority of three, and only a process that **measures** which stage-2 fits recovers it. Without this control the capability and the research process would be confounded.

## The other arms

- **Frozen** (the inherited single mechanism): 0.7356.
- **Random over atomic mechanisms** (no generator expansion): 0.8297.
- **Cold** (re-measures every generation): 0.9425 at a marginal total of 3936, against 526 (L0), 568 (L1), 524 (L2) warm.
- **Collective** (three lineages pooling their meta-devidence, 36 worlds): 0.9669 against **one lineage at the same 36-world volume**: 0.9669. NOT_SUPPORTED — pooling provenance bought nothing at equal volume.
- **Transfer** to an unfamiliar family (N5, parity(5) XOR AND): 1.0000 against 0.4875 for the inherited mechanism.
- **Process transfer** (meta-dev drawn only from N5): atomic 0.8303 → pipeline 0.9272 → error-driven 0.9647. H11 (step-2 gate) NOT_SUPPORTED; H12 (final policy) SUPPORTED.
- **Persistence:** a SIGKILLed writer resumed with **0 duplicates**, **0 lost records**, an identical id set and a valid chain.
- **Governance:** SUPPORTED — memory grants no authority, a tampered record is detected, a duplicate is refused.

## Hypotheses

| hypothesis | verdict |
|---|---|
| `H1_level1_cognitive_gain` | **SUPPORTED** |
| `H2_level2_composed_capability` | **SUPPORTED** |
| `H3_level3_improver_improved` | **SUPPORTED** |
| `H4_compounding_second_step` | **NOT_SUPPORTED** |
| `H5_inheritance_saves_work` | **SUPPORTED** |
| `H6_controls_fail` | **SUPPORTED** |
| `H7_persistence` | **SUPPORTED** |
| `H8_collective_vs_isolated` | **NOT_SUPPORTED** |
| `H9_transfer_unfamiliar` | **SUPPORTED** |
| `H11_process_transfers` | **NOT_SUPPORTED** |
| `H12_process_transfer_final_policy` | **SUPPORTED** |
| `H10_governance` | **SUPPORTED** |

## What this does and does not show

It shows, on three independent lineages and on campaigns the search never saw, that a governed research process can acquire a capability no single mechanism has, that one further improvement of that process is measurable and replicated, and that a hand-written constant is materially worse than the measured selection. It does **not** show compounding: a second meta-step did not improve on the first, and that plateau is published. It is not AGI, not general intelligence, and not evidence of unrestricted RSI.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL** · external review: NOT_OBTAINED.
