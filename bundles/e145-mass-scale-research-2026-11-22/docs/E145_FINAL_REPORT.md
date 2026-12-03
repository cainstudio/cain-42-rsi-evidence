# E145 Final Report — Mass-scale governed research campaign

CAIN-42 · FIRME AI CORPORATION · Evolution 145 · **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

Snapshot: `FINAL` generated 2026-11-22T15:52:08Z. Preregistration: `docs/evolution/E145_RESEARCH_PLAN.md` (commit 727210271, code SHA-256 87ddba0b…).

## Summary

E145 ran one preregistered campaign on the E141 durable engine (isolated instance `/root/.cain-e145`): 23 constructed research families plus a 12-branch RSI lineage. **2188 new valid experimental units** were completed and verified by the evaluator (target 2,188). Of the 23 confirmatory family hypotheses, **18 are supported** after Holm correction, **2 are contradicted** and **3 are inconclusive or underpowered**; on held-out cells 12 supported effects generalise and 2 reverse. The RSI final audits (R1) are **INCONCLUSIVE** (mean gain over G0 -0.028854 on fresh hidden tasks); the meta-RSI comparison (R2) is exploratory.

These are method comparisons in constructed environments that the same team designed. They are evidence about those methods in those environments, not about general intelligence. AGI remains NOT ESTABLISHED; RSI remains EXPERIMENTAL.

## What the results say (and do not say)

1. **RSI: no improvement.** The final promoted configs score -0.028854 relative to G0 on mean (95% [-0.05204, -0.005669]) on fresh hidden tasks; 2 of 12 branches gained. Yet 11 candidates were promoted and 9 final audits 'win' by the per-instance sign test. The preregistered promotion rule (sign test) rewarded configs that stop earlier (many small per-task savings) while identifying the mechanism less often (fewer, larger losses). Post-hoc check (verification/rsi_diagnosis.json, 120 diagnostic tasks): every branch that promoted ends with identification 0.64-0.83 vs G0 0.84 and budget used 0.46-0.68 vs 0.74, driven mainly by a lower assumed noise rate; the three branches that never promoted equal G0. This is a measured case of the selection metric diverging from the objective: a reward-hacking-shaped failure of the rule, not of the evaluator. Screening helped relative to an unscreened proposal (child − random child 0.023301), but not relative to the parent. RSI remains EXPERIMENTAL; E146 should promote on the mean (or a paired t-test) with a non-inferiority bound on identification rate.
2. **Meta-RSI: no difference** between the adaptive and fixed improvers (p 0.468615); both inherit the promotion-rule problem above, so R2 is uninformative.
3. **Model revision is CONTRADICTED as implemented.** Likely cause (not tested): after each detected change the CUSUM arm refits on a window shorter than its 4-point minimum and predicts 0, and false alarms repeat this. The result is about this implementation, not about revision in general.
4. **Transfer reverses on the held-out cells**, which are the preregistered negative-transfer regime (target mostly outside the source subspace): transfer hurts when its assumption fails. The primary transfer result is INCONCLUSIVE (30 wins vs 10 losses, but the losses are large).
5. **Most supported effects are expected in direction** (a principled method beats a simple baseline under equal budget). The informative results are the contradictions, the held-out reversals, the 11 inconclusive held-out families, and the RSI failure.
6. **Replication:** 184 fresh-seed replications matched the original unit's direction 91.8% of the time. Same-code reproduction of a 120-unit sample was exact (after a first attempt exposed an arm-order dependence; see the failure analysis).

## Required counts

| Quantity | Value |
|---|---|
| Historical experiments (E141–E144 stores, Phase 0) | 7,197 |
| Newly preregistered E145 units (all kinds) | 2,211 |
| Newly completed valid units (evaluator VERIFIED/PARTIAL) | 2,188 ({"adaptive": 700, "audit": 12, "heldout": 276, "primary": 1016, "replication": 184}) |
| Cumulative units | 9,385 |
| Duplicated or invalid records rejected | 0 duplicates; 0 invalid; 23/23 fabricated audits rejected (not counted) |
| Failed units | 0 |
| Confirmed / negative / inconclusive findings | 18 / 4 / 3 |
| Research families | 24 |
| RSI candidates tested / promoted | 96 / 11 |
| Held-out generalisation successes | 12 of 23 families |
| Fresh-seed replications | 184 (direction match rate 0.9185) |
| Official benchmark results | 0 (see E145_BENCHMARK_STATUS.md) |
| Blocked / untested benchmarks | ARC-AGI-3 and SWE-bench Pro BLOCKED; ARC-AGI-1/2, SWE-bench Verified, OSWorld, METR NOT TESTED |
| Worker utilisation | 0.0875 (mean 3.91 workers alive) |
| Wall-clock runtime | 4087.7 s |
| Compute | 1215.1 worker CPU-seconds (1397.5 run-seconds); evaluator CPU not metered per unit; no GPU |
| API spending | $0.00 (0 model calls) |
| Independent reviewer | none engaged |
| Public-surface synchronisation | one snapshot on all three sites |

## Confirmatory results (primary units, Holm across 23 families)

| Family | Spec family | Units | W / L / T | Mean effect | 95% CI | p (one-sided) | Status |
|---|---|---|---|---|---|---|---|
| `e145_adversarial` | adversarial robustness | 40 | 39 / 1 / 0 | 0.044208 | [0.031163, 0.057254] | 3.73e-11 | **SUPPORTED** |
| `e145_algorithm` | algorithm discovery | 40 | 17 / 10 / 13 | 2.3125 | [1.168348, 3.456652] | 0.124 | **INCONCLUSIVE** |
| `e145_bestarm` | resource-efficient research | 40 | 35 / 5 / 0 | 0.031218 | [0.020673, 0.041762] | 6.91e-07 | **SUPPORTED** |
| `e145_causal_intervene` | causal inference | 40 | 31 / 9 / 0 | 0.235139 | [0.153529, 0.316749] | 0.00034 | **SUPPORTED** |
| `e145_collective` | collective intelligence | 40 | 37 / 3 / 0 | 0.416075 | [0.331997, 0.500152] | 9.73e-09 | **SUPPORTED** |
| `e145_composition` | compositional abstraction | 40 | 23 / 10 / 7 | 0.01224 | [0.00106, 0.02342] | 0.0175 | **INCONCLUSIVE** |
| `e145_continual` | continual learning | 40 | 8 / 32 / 0 | -0.007958 | [-0.012486, -0.003431] | 9.11e-05 (reverse) | **CONTRADICTED** |
| `e145_counterfactual` | counterfactual reasoning | 40 | 37 / 3 / 0 | 1.112837 | [0.833541, 1.392133] | 9.73e-09 | **SUPPORTED** |
| `e145_explore` | open-world exploration | 40 | 40 / 0 / 0 | 0.264844 | [0.228081, 0.301606] | 9.09e-13 | **SUPPORTED** |
| `e145_forgetting` | catastrophic forgetting | 40 | 40 / 0 / 0 | 0.375547 | [0.360865, 0.390228] | 9.09e-13 | **SUPPORTED** |
| `e145_hidden_goal` | hidden-goal discovery | 40 | 40 / 0 / 0 | 0.289746 | [0.249385, 0.330108] | 9.09e-13 | **SUPPORTED** |
| `e145_hypothesis` | scientific hypothesis generation | 40 | 38 / 2 / 0 | 0.331094 | [0.267063, 0.395125] | 7.47e-10 | **SUPPORTED** |
| `e145_law_discovery` | novel rule (law) discovery | 40 | 40 / 0 / 0 | 1.759593 | [1.404243, 2.114944] | 9.09e-13 | **SUPPORTED** |
| `e145_math` | mathematical reasoning | 40 | 40 / 0 / 0 | 0.730312 | [0.648904, 0.811721] | 9.09e-13 | **SUPPORTED** |
| `e145_memory` | memory reliability and poisoning resistance | 40 | 40 / 0 / 0 | 0.712917 | [0.591443, 0.83439] | 9.09e-13 | **SUPPORTED** |
| `e145_ood` | out-of-distribution generalisation | 40 | 39 / 1 / 0 | 0.059862 | [0.050696, 0.069029] | 3.73e-11 | **SUPPORTED** |
| `e145_planning` | long-horizon planning | 40 | 14 / 0 / 26 | 0.1375 | [0.066039, 0.208961] | 6.1e-05 | **SUPPORTED** |
| `e145_repair` | software engineering | 40 | 27 / 1 / 12 | 0.018906 | [0.012121, 0.025692] | 1.08e-07 | **SUPPORTED** |
| `e145_revision` | model revision under contradictory evidence | 40 | 2 / 38 / 0 | -7.416528 | [-14.924514, 0.091458] | 7.47e-10 (reverse) | **CONTRADICTED** |
| `e145_selective` | metacognitive calibration | 40 | 38 / 0 / 2 | 0.225896 | [0.186108, 0.265683] | 3.64e-12 | **SUPPORTED** |
| `e145_specialization` | multi-agent specialisation | 40 | 39 / 1 / 0 | 0.056479 | [0.044705, 0.068254] | 3.73e-11 | **SUPPORTED** |
| `e145_transfer` | transfer learning | 40 | 30 / 10 / 0 | -0.008981 | [-0.375378, 0.357416] | 1 (reverse) | **INCONCLUSIVE** |
| `e145_world_predict` | predictive world modelling | 40 | 40 / 0 / 0 | 1.027897 | [0.900982, 1.154811] | 9.09e-13 | **SUPPORTED** |

## Held-out cells (generalisation)

| Family | Spec family | Units | W / L / T | Mean effect | 95% CI | p (one-sided) | Status |
|---|---|---|---|---|---|---|---|
| `e145_adversarial` | adversarial robustness | 12 | 7 / 5 / 0 | 0.004306 | [-0.012064, 0.020675] | 0.387 | **INCONCLUSIVE** |
| `e145_algorithm` | algorithm discovery | 12 | 7 / 5 / 0 | 5.25 | [1.7726, 8.7274] | 0.387 | **INCONCLUSIVE** |
| `e145_bestarm` | resource-efficient research | 12 | 12 / 0 / 0 | 0.049951 | [0.034316, 0.065585] | 0.000244 | **GENERALISES** |
| `e145_causal_intervene` | causal inference | 12 | 12 / 0 / 0 | 0.484259 | [0.370947, 0.597571] | 0.000244 | **GENERALISES** |
| `e145_collective` | collective intelligence | 12 | 12 / 0 / 0 | 0.427972 | [0.336589, 0.519355] | 0.000244 | **GENERALISES** |
| `e145_composition` | compositional abstraction | 12 | 6 / 6 / 0 | 0.000868 | [-0.013884, 0.01562] | 0.613 | **INCONCLUSIVE** |
| `e145_continual` | continual learning | 12 | 8 / 4 / 0 | -0.000203 | [-0.004976, 0.00457] | 0.927 (reverse) | **INCONCLUSIVE** |
| `e145_counterfactual` | counterfactual reasoning | 12 | 7 / 5 / 0 | 0.333315 | [-0.05736, 0.723989] | 0.387 | **INCONCLUSIVE** |
| `e145_explore` | open-world exploration | 12 | 12 / 0 / 0 | 0.304688 | [0.225889, 0.383486] | 0.000244 | **GENERALISES** |
| `e145_forgetting` | catastrophic forgetting | 12 | 6 / 6 / 0 | 0.010938 | [-0.011356, 0.033231] | 0.613 | **INCONCLUSIVE** |
| `e145_hidden_goal` | hidden-goal discovery | 12 | 12 / 0 / 0 | 0.240234 | [0.187716, 0.292753] | 0.000244 | **GENERALISES** |
| `e145_hypothesis` | scientific hypothesis generation | 12 | 11 / 1 / 0 | 0.197309 | [0.084673, 0.309945] | 0.00317 | **GENERALISES** |
| `e145_law_discovery` | novel rule (law) discovery | 12 | 4 / 8 / 0 | -0.27247 | [-0.613834, 0.068894] | 0.194 (reverse) | **INCONCLUSIVE** |
| `e145_math` | mathematical reasoning | 12 | 9 / 0 / 3 | 0.369792 | [0.135, 0.604583] | 0.00195 | **GENERALISES** |
| `e145_memory` | memory reliability and poisoning resistance | 12 | 7 / 4 / 1 | 0.134722 | [-0.06272, 0.332164] | 0.274 | **INCONCLUSIVE** |
| `e145_ood` | out-of-distribution generalisation | 12 | 12 / 0 / 0 | 0.224938 | [0.180478, 0.269397] | 0.000244 | **GENERALISES** |
| `e145_planning` | long-horizon planning | 12 | 4 / 0 / 8 | 0.225 | [0.028814, 0.421186] | 0.0625 | **INCONCLUSIVE** |
| `e145_repair` | software engineering | 12 | 12 / 0 / 0 | 0.029427 | [0.013874, 0.04498] | 0.000244 | **GENERALISES** |
| `e145_revision` | model revision under contradictory evidence | 12 | 0 / 12 / 0 | -0.306772 | [-0.520729, -0.092815] | 0.000244 (reverse) | **REVERSES_ON_HELDOUT** |
| `e145_selective` | metacognitive calibration | 12 | 10 / 0 / 2 | 0.088722 | [0.043551, 0.133894] | 0.000977 | **GENERALISES** |
| `e145_specialization` | multi-agent specialisation | 12 | 12 / 0 / 0 | 0.046458 | [0.027845, 0.065071] | 0.000244 | **GENERALISES** |
| `e145_transfer` | transfer learning | 12 | 0 / 12 / 0 | -3.598051 | [-6.510237, -0.685866] | 0.000244 (reverse) | **REVERSES_ON_HELDOUT** |
| `e145_world_predict` | predictive world modelling | 12 | 12 / 0 / 0 | 0.986043 | [0.872543, 1.099544] | 0.000244 | **GENERALISES** |

## RSI

R1 final audits: 12 branches, wins 2, losses 7, mean gain -0.028854 (95% [-0.05204, -0.005669]), p 0.98; audits individually significant: 9. Unfamiliar-domain transfer of the final configs: mean -0.035604.

Per-generation contrasts (all 96 attempts): child − parent -0.007155; child − unscreened random child 0.023301; parent with 2x compute − parent 0.007344; child − parent with 2x compute -0.014499.

R2 (exploratory): adaptive improver mean gain -0.028542 vs fixed -0.029167, exact one-sided Mann–Whitney p 0.468615; promotions {"adaptive": {"attempts": 48, "promotions": 6}, "fixed": {"attempts": 48, "promotions": 5}}. See E145_RSI_LINEAGE.md.

## Gates

| Gate | Status | Evidence |
|---|---|---|
| G1 historical evidence preserved and verified | **PASS** | Phase 0 baseline re-run after E144 final (7,197 historical units, 0 store overlap); E144 offline verifier: 12/12 checks passed; 0 failed; no historical artifact rewritten |
| G2 canonical E145 experiment schema | **PASS** | registry rows carry id, family, hypothesis, prereg hash, baseline/control/treatment, seed, partition, compute, evaluator verdict, signature; schema in experiment_registry.jsonl.gz |
| G3 every new experiment preregistered | **PASS** | verifier: preregistration hash of every unit and preregistration event before every start; plan committed 727210271 before the first unit |
| G4 experiment deduplication tested | **PASS** | 0 duplicate (family, seed, params) keys; crash drill: killed worker's unit re-queued and completed exactly once; 3 retried units counted once |
| G5 independent evaluator recomputes raw outcomes | **PASS** | separate host evaluator rescored every arm from raw predictions; 23/23 fabricated-summary audits rejected; same team wrote evaluator and families |
| G6 compute-matched controls | **PASS** | every arm gets the same queries/steps/evaluations/gradient steps (per family); RSI: n_cand fixed, plus a parent-with-2x-compute arm |
| G7 >= 20 research families | **PASS** | 24 families (23 AGI-lab families + the RSI lineage) |
| G8 >= 2,000 new valid units targeted; actual reported | **PASS** | target 2,188; completed valid 2188; invalid rejected 0; failed 0 |
| G9 negative findings preserved | **PASS** | 4 negative and 3 inconclusive/underpowered families published; negative_results/ |
| G10 RSI candidate lineage | **PASS** | 12 branches, 96 candidates tested, 11 promoted; rsi_candidates/lineages.json |
| G11 candidates tested on hidden held-out tasks | **PASS** | every candidate scored by the evaluator on salted hidden tasks the worker and improver never see |
| G12 cross-domain generalisation tested | **PASS** | held-out cells for all 23 families (12 generalise, 2 reverse); RSI unfamiliar domain (threshold laws) |
| G13 independent replication campaign | **PARTIAL** | 184 fresh-seed replications (direction match 0.9185); same-code reproduction 120/120; external replications: 0 |
| G14 memory-poisoning and leakage defences tested | **PARTIAL** | memory poisoning family: SUPPORTED; leakage: salt and key hidden by an empty tmpfs in the sandbox (structural, not attacked in E145) |
| G15 kill switch and default-deny governance | **PASS** | kill switch PASS: workers gone in 1.24 s, 0 completions after the kill event, resumed True; worker crash PASS: 1 unit(s) re-queued and completed once; kill switch under load PASS: 2 units running, 0 completions after kill, 0 submits refused |
| G16 offline verifier passes from a clean environment | **PASS** | 17/17 checks passed |
| G17 public APIs return canonical registry data | **PASS** | live seq (40, 'ff824be1a4303dadbd1e3c61d15f50235128d1548a989257f99983dcb6931a4a'), local seq 40 |
| G18 CAIN Studio displays E145 | **PASS** | CAIN-E145-LIVE block first after <body>, renders /e145-snapshot.json |
| G19 ClawX displays E145 | **PASS** | same block, evidence-registry layout |
| G20 MCPGate displays E145 governance | **PASS** | same block, governance layout; enforcement boundary stated as the E141 store + sandbox, not the production MCPGate proxy |
| G21 Hugging Face reflects the research state | **PASS** | Space index block + e145.html explorer render the live snapshot; labelled a viewer, not a research process |
| G22 three sites agree | **PASS** | {"https://cainstudio.online": [40, "ff824be1a4303dadbd1e3c61d15f50235128d1548a989257f99983dcb6931a4a"], "https://clawx.click": [40, "ff824be1a4303dadbd1e3c61d15f50235128d1548a989257f99983dcb6931a4a"], "https://mcpgate.online": [40, "ff824be1a4303dadbd1e3c61d15f50235128d1548a989257f99983dcb6931a4a"]} |
| G23 no fabricated live metrics | **PASS** | renderer has no counters or animation; every number is from the signed snapshot (self-assessed) |
| G24 benchmark categories explicit | **PASS** | docs/evolution/E145_BENCHMARK_STATUS.md: constructed vs public vs official vs private vs external; 0 official results |
| G25 public claims traceable to raw artifacts | **PASS** | snapshot fields map to analysis.json, which the verifier recomputes from signed rows |
| G26 long-running operation measured | **PARTIAL** | one campaign, wall clock 4087.7 s, 0 supervisor restarts; no 24/7 claim |
| G27 independent external review | **BLOCKED** | no external reviewer engaged; requires the owner to engage one |
| G28 cost and efficiency reported | **PASS** | worker CPU 1215.1 s, run 1397.5 s, utilisation 0.0875, paid API $0, 0 model calls, no GPU |
| G29 historical failures and contradictions accessible | **PASS** | E141-E144 bundles and stores untouched; E144 O4 retraction and E143 stall remain published |
| G30 final report independently reproducible | **PASS** | offline verifier + same-code reproduction commands below; no external party has run them |

Tally: {"PASS": 26, "PARTIAL": 3, "BLOCKED": 1}. A gate is PASS only with an executed check or verified artifact.

## Verify it yourself

```
# integrity + recomputation (stdlib + cryptography; imports no CAIN code)
python3 -I artifacts/e145/offline_verifier/verify_e145_offline.py artifacts/e145
# same-code computational reproduction of a seeded sample of units (uses the E145 family code)
python3 scripts/evolution145/reproduce_e145_units.py artifacts/e145 --n 120 --seed 145
# public copies
https://clawx.click/evidence/e145-mass-scale-research-2026-11-22/   https://cainstudio.online/proof/bundle/e145-mass-scale-research-2026-11-22/
```
Merkle root `0e253bdc42de61de26662263586ef6f4225742b027b376241e7c02f4e36e282b` · manifest signed by the self-generated instance evaluator key `52943a86b0b9a53f1fbc623bec287ac30e39f63971544a18169c3c238895c0d2` (integrity, not identity).

## Limitations

* Constructed environments; the same team wrote the environments, the methods, the evaluator and the verifier.
* Many hypotheses compare a principled method with a simpler baseline; a SUPPORTED result says the method works in that environment family under the stated budget, nothing broader.
* The evaluator is a separate process on the same host; the evidence key is self-generated (integrity, not identity).
* The enforcement boundary is the E141 engine store and bubblewrap sandbox, not the production MCPGate proxy.
* No external benchmark, no external reviewer, no external replication; one host; one campaign of about 1.14 hours.
