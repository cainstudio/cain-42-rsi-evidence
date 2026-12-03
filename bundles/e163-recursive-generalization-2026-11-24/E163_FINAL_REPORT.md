# E163 Final Report — Recursive Generalization

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## The central question, answered
Can the improved proposer generate better future improvements than the frozen original under equal
per-campaign compute on families it has never seen?

**INCONCLUSIVE.** P1 and P0 are the **same proposer in this run** (the in-sample candidate was rolled back after failing its own meta-dev gate), so the difference is exactly 0: **H3 is a null comparison by construction**, not a measured loss.
The pre-registered minimum meaningful effect is +0.02.

**The dev→sealed transfer failure is the headline.** The in-sample improver **did not clear its own meta-dev gate** (best 0.8439 vs base 0.8439, gain +0.0000 < MDE). It was rolled back, so P1 = P0 by construction and H3 is a null comparison, not a measured loss.

The validation-aware improver **did clear its held-out meta-validation gate** (0.6153 → 0.6540, +0.0387) and was promoted. It was then **worse than the frozen proposer on sealed G2–G4** (-0.01105, 95% CI [-0.020836, -0.001265], H16 CONTRADICTED).

This is the same failure mode E162 reported for candidates selected on pooled development score, now
reproduced one level up: the *selection signal itself* (meta-dev, or within-family meta-validation)
does not predict cross-family performance. Held-out tasks drawn from the same families are not a
sufficient generalization test.

## Generalization ladder (sealed; never averaged away)
| Level | frozen G0 procedure | P0 output | P1 output | P2 output | validation-aware |
|---|---|---|---|---|---|
| G1 | +0.6134 | +0.6474 | +0.6474 | +0.6465 | +0.6465 |
| G2 | +0.4400 | +0.5456 | +0.5456 | +0.5253 | +0.5253 |
| G3 | +0.7410 | +0.7696 | +0.7696 | +0.7639 | +0.7639 |
| G4 | +0.6334 | +0.6685 | +0.6685 | +0.6637 | +0.6637 |

H1 (P1 vs frozen baseline, pooled G1–G4): **INCONCLUSIVE** — +0.052604 (CI [0.004502, 0.100707], raw p 0.0183, Holm p 0.20130349984665546). The Cohen's-dz sign test and the cluster CI are in the JSON.
H2 (positive in ≥3 distinct domains): **NOT_SUPPORTED** — positive domains [].

Per-level detail:
| Level | H1 diff | H1 p | H3 diff | H3 p |
|---|---|---|---|---|
| G1 | +0.0340 | 0.2877 | +0.0000 | 1.0000 |
| G2 | +0.1057 | 0.0433 | +0.0000 | 1.0000 |
| G3 | +0.0286 | 0.1830 | +0.0000 | 1.0000 |
| G4 | +0.0351 | 0.0796 | +0.0000 | 1.0000 |

## RSI: improve the improver
- **M0 → M1**: in-sample meta-dev 0.8439 → 0.8439 (+0.0000); promoted: **False**.
- **M1 → M2**: meta-dev 0.8021 vs parent 0.7693; promoted: **True**.
- **Validation-aware M1v**: held-out meta-validation 0.6153 → 0.6540 (+0.0387); promoted: **True**.
- H4 (P2 vs P1): **CONTRADICTED** — -0.01105 (p 0.9835). P2 was *worse* than P1, so the second generation did not compound; the promotion gate promoted a small sealed regression.
- H13 (sealed wins per 1000 evaluations): **NOT_SUPPORTED** — P1 3.90625 vs P0 3.90625; relative 0.0, material: False.
  One-off meta cost: 589824 evaluations = **128.0 campaigns**; break-even **no break-even (P1 has no rate advantage)**. The cost is not repaid on this experiment.

Exploratory validation-aware, per level:
| Level | diff | p | 95% CI |
|---|---|---|---|
| G2 | -0.0204 | 0.9500 | -0.0430..+0.0023 |
| G3 | -0.0057 | 0.8170 | -0.0176..+0.0062 |
| G4 | -0.0048 | 0.8805 | -0.0122..+0.0027 |

### Exploratory (post-hoc, disclosed): complementary integration
The preregistered H7 rule (`evidence_weighted`) returned exactly the best individual branch, so H7 is
`NOT_TESTABLE`. The other integration rules were run as specified but not given their own hypothesis.
Read post-hoc, **field-wise integration with held-out verification** (`conflict_aware` /
`causal_compatible`) beat the best individual branch:
| rule | mean diff | raw p | Holm p | wins/losses |
|---|---|---|---|---|
| best_of | +0.0000 | 1.0000 | 1.0000 | 0/0 |
| majority | +0.0093 | 0.3073 | 0.9219 | 31/23 |
| evidence_weighted | +0.0000 | 1.0000 | 1.0000 | 0/0 |
| causal_compatible | +0.0453 | 0.0006 | 0.0030 | 33/20 |
| conflict_aware | +0.0453 | 0.0006 | 0.0030 | 33/20 |
This is **exploratory and post-hoc**: it is computed from the same sealed rows after the primary
analysis, it is not in the Holm family, and it must be replicated before any claim. If it replicates,
it is a genuine finding: *combining* diverse research branches under held-out verification works where
*selecting* one policy on a single dev/validation metric does not.

## Collective, integration, memory, causal
- H5 heterogeneous collective vs strongest single: **INCONCLUSIVE** (arms {'independent_k4': 0.661421, 'adaptive': 0.661421, 'homogeneous_k4': 0.661421, 'hierarchical': 0.661421, 'heterogeneous_k4': 0.653612, 'single': 0.661421}; diversity {'independent_k4': {'distinct_over_seeds': 1, 'identical_to_single': True}, 'adaptive': {'distinct_over_seeds': 1, 'identical_to_single': True}, 'homogeneous_k4': {'distinct_over_seeds': 1, 'identical_to_single': True}, 'hierarchical': {'distinct_over_seeds': 1, 'identical_to_single': True}, 'heterogeneous_k4': {'distinct_over_seeds': 3, 'identical_to_single': False}, 'single': {'distinct_over_seeds': 1, 'identical_to_single': True}})
- H6 adaptive vs best fixed: **NOT_TESTABLE**
- H7 evidence-weighted integration vs best individual: **NOT_TESTABLE** (rules {'conflict_aware': 0.662902, 'causal_compatible': 0.662902, 'best_individual': 0.617625, 'evidence_weighted': 0.617625, 'majority': 0.626962, 'best_of': 0.617625}; diversity {'conflict_aware': {'distinct_over_seeds': 5, 'identical_to_best_individual': False}, 'causal_compatible': {'distinct_over_seeds': 5, 'identical_to_best_individual': False}, 'best_individual': {'distinct_over_seeds': 5, 'identical_to_best_individual': True}, 'evidence_weighted': {'distinct_over_seeds': 5, 'identical_to_best_individual': True}, 'majority': {'distinct_over_seeds': 6, 'identical_to_best_individual': False}, 'best_of': {'distinct_over_seeds': 5, 'identical_to_best_individual': True}})
- H8 verified memory vs no memory: **INCONCLUSIVE**
- H9 capability retention: **INCONCLUSIVE** (P2−P1 on G1/G2 = -0.010297, CI [-0.023455, 0.00286])
- H11 active causal interventions vs passive/random: **INCONCLUSIVE** — active {'n': 16, 'entropy': 0.00047, 'map_accuracy': 0.75, 'edge_f1': 0.6875, 'true_post': 0.75} vs passive {'n': 16, 'entropy': 0.07651, 'map_accuracy': 0.5625, 'edge_f1': 0.5625, 'true_post': 0.534344} vs random {'n': 16, 'entropy': 0.001751, 'map_accuracy': 0.75, 'edge_f1': 0.6875, 'true_post': 0.75}

**A collective that returns the same procedure as the single researcher is NOT a collective advantage.**
Where arms produced identical outputs the verdict is `NOT_TESTABLE`, not `SUPPORTED`.

## What actually ran, and what did not
- **Ran:** 276.6 s wall clock; 6 proposer seeds per arm; sealed tasks {'G1': 16, 'G2': 15, 'G3': 12, 'G4': 12}; $0 external API; 0 model calls; 0 weights trained.
- **Blocked:** external reproduction (H14 is a clean-room statistical recomputation and a sealed re-execution, not a third party), third-party audit, multi-day soak, production MCPGate, PBFT (cluster quarantined after the 2026-11-23 mr-03 incident).
- **Negative and inconclusive results are preserved** in `negative-results/` and are not rewritten. Nothing here is a promotion of a capability claim.

## What E163 establishes
1. **The proposer did not improve in the way the thesis requires.** In this run the in-sample improver found no policy better than the frozen proposer on meta-dev; the validation-aware improver improved within-family validation and was still worse on sealed. Neither is evidence of effective RSI.
2. **The promotion gate is noisy.** The second in-sample generation (M2) was promoted on a meta-dev comparison (0.769 → 0.802) and was *worse* on sealed (-0.0111, H4 CONTRADICTED). A dev gate can promote a regression.
3. **Within-family validation is not a generalization test.** Held-out tasks from the same families did not protect against cross-family loss. This is the central negative finding of E163.
4. **Procedure genomes carry some cross-domain signal** (random-genome quality on development tasks correlates with sealed quality), but that is a property of the procedure space, not evidence that the proposer improved.
5. **Collective arms mostly collapsed.** Four of six collective arms returned exactly the single researcher's procedure; only the heterogeneous arm differed and it was not better. No collective advantage is claimed.
6. **The one positive direction is complementary integration** (exploratory, post-hoc, +0.0453); it needs a preregistered replication.
7. **The meta cost is not repaid.** Finding a policy cost 128.0 campaigns and P1 has no sealed rate advantage, so there is no break-even. Meta-improvement is not economically justified yet.
8. **Governance and verification held** (H15 SUPPORTED, H14 SUPPORTED), with the boundary and independence limits stated, not overstated.

## Limits (binding)
- The three domains share the observe-a-scalar-and-choose interface; they do not share generators or mechanics. This is not an external benchmark.
- The same team wrote the tasks, proposer, evaluator and verifier. The evidence key is self-generated (integrity, not identity).
- The governance boundary is loopback on one host, not production MCPGate.
- No AGI, human-level intelligence, unrestricted RSI, consciousness or certification is claimed.

## What E164 should investigate next
1. Replace the scalar-observation interface with genuinely different research interfaces (code editing, experiment design, literature-grounded hypothesis generation).
2. Test whether a *learned* proposer (not a policy selected from a designed library) transfers; the current improver selects from a hand-designed policy genome.
3. Make the improver's selection signal a held-out meta-validation split by default — the exploratory H16 result shows that within-family validation alone is not enough — and replicate the exploratory H17 integration gain before any claim.
4. Price the meta cost against repeated real campaigns; stop when break-even exceeds the planned horizon.
5. Obtain an external, separately administered replication before any second promotion claim.
