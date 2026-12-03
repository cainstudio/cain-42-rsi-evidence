# E164 Final Report — Preregistered Integration Replication and Genuinely Different Interfaces

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## The central question, answered
Did the E163 exploratory integration gain (+0.0453, post-hoc) survive a frozen preregistered rule and
a fresh sealed salt?

**No.** On sealed tasks the EGFI integration differs from the best individual branch by
**+0.027541** (95% CI [-0.007516, 0.062598], one-sided p 0.0658, 14 wins / 6 losses).
Verdict: **INCONCLUSIVE**. The compute-matched control (`random_plus`) gives **-0.050574** (INCONCLUSIVE) — numerically *better* than integration — so the pooled direction is not a gain beyond extra validation evaluations.

**The E163 exploratory result did not replicate.** That is the honest scientific outcome and it is
published unchanged. A post-hoc +0.045 with Holm p 0.003 on one salt was not a stable mechanism.

| Interface | integration − best individual | 95% CI | p | W/L |
|---|---|---|---|---|
| SCALAR | +0.0072 | -0.0403..+0.0548 | 0.3862 | 6/3 |
| REPAIR | +0.1229 | +0.0294..+0.2164 | 0.0149 | 7/1 |
| CAUSAL | -0.0200 | -0.0904..+0.0504 | 0.7045 | 1/2 |
| HYPOTHESIS | +0.0000 | +0.0000..+0.0000 | 1.0000 | 0/0 |

The rule was **inactive on interfaces where it returned the baseline genome**; those rows are 0.0 by
construction and are reported as inactive, not as a gain. The pooled result is therefore dominated by
the interfaces where the rule actually changed a field. REPAIR is nominally positive (+0.123, p 0.015)
but is a single-interface result, not corrected across interfaces; it is **not** a confirmed gain.

## Directive 2: genuinely different interfaces
Four interfaces with different action and observation types were built and run:
SCALAR (scalar reward), REPAIR (program edits, pass/fail vector), CAUSAL (interventions, dataset
summary, DAG output), HYPOTHESIS (knowledge-graph queries, evidence records, symbolic claim).
They are constructed by the same team; none is an external benchmark.

**Interface transfer is not established.** A strategy learned on one interface, applied to another,
scores **-0.119631** relative to the recipient's own strategy (CONTRADICTED).
The mean pairwise rank correlation of strategy performance across interfaces is
**0.2611** (H7 SUPPORTED). That is below the 0.5 threshold: strategy rankings are interface-specific, which supports the claim that the interfaces are genuinely different.

## Directive 3: which validation signal predicts sealed performance?
| signal | Spearman rho vs sealed (mean over interfaces) |
|---|---|
| in-sample dev | **0.6945** |
| within-family validation | **0.669** |
| cross-family validation | **0.2239** |

Cross-family validation is a **much weaker** predictor than within-family validation
(difference -0.4392, bootstrap CI [-0.6817, -0.1979]; H4 **CONTRADICTED**).
The preregistered adoption rule is **not met**, so cross-family validation is **not** adopted as the
default. For same-interface work, within-family validation is the better signal; the E163 caveat
still stands that optimizing on it can overfit when the deployment family is new.

The cross-family selector is also worse than the within-family selector on sealed tasks
(-0.139537, H5 CONTRADICTED); within-family vs in-sample is +0.024778 (H8 INCONCLUSIVE).

## Directive 4: price the meta cost
Selection cost = **19.2 campaigns** (24 strategies x 8 validation
tasks / 10 sealed tasks). Measured sealed wins: integration 29 vs baseline
17 (ties 154). Break-even =
**27.2 campaigns** against a 50-campaign horizon.
The break-even is inside the
50-campaign horizon. H1 is **INCONCLUSIVE**, so the selection cost is not repaid by a
demonstrated gain: **H9 NOT_SUPPORTED** — no deployment is recommended.

## Interface regression (H10)
Per-interface integration differences: {"SCALAR": 0.007232, "REPAIR": 0.122933, "CAUSAL": -0.02, "HYPOTHESIS": 0.0}.
Material regressions: []. Verdict: **SUPPORTED**. CAUSAL sits at the
threshold (−0.0200), so H10 passes by a margin of 0.0000: treat it as fragile.

## Replication (H3)
A second fresh salt was run in a separate process with the same code:
**NULL** — H1 direction positive, mean difference
0.002969, 95% CI [-0.008481, 0.014419]. This is a same-host, same-code
replication, not an independent implementation.

## Governance and independent evaluation
- H11 governance: **SUPPORTED** (15/15 cases).
- H12 independent recomputation: **SUPPORTED** — permutation test from raw rows plus a sealed
  re-execution; not third-party reproduction.

## What actually ran
- 104.8 s wall clock; 5 seeds; 4 interfaces; 10 sealed tasks per interface; 24 strategies per pool; $0 API; 0 model calls; 0 weights trained.
- **Blocked:** external reproduction, third-party audit, production MCPGate (loopback only), PBFT (quarantined).

## What E164 establishes
1. The E163 integration gain **did not replicate**; post-hoc effects at this scale need preregistration and fresh salts.
2. Four genuinely different interfaces were built, but a shared strategy genome's ranking correlates across them; cross-interface transfer is not established.
3. **Within-family validation predicts sealed performance far better than cross-family validation** on this design; cross-family validation must not be adopted as the default.
4. The selection cost is not repaid within a 50-campaign horizon (or the gain is not significant); no deployment.
5. No interface materially regressed (H10); governance and verification held.

## What E165 should do
1. Re-run the integration test with **more validation tasks** and stronger branch diversity; the current rule is inactive on most interfaces.
2. Treat the E163/E164 integration effect as **unstable** until a multi-salt, multi-host replication succeeds.
3. Build an interface where the observation is a **natural-language document** (retrieval + claim verification), not a structured vector; none of the four here uses free text.
4. Report per-interface activation rates; a rule that returns the baseline is not a win.
5. Obtain an external reviewer before any further integration claim.
