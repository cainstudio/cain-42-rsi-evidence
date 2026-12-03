# E239 — Final report: model-proposed research policies under a hard budget

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: NOT_SUPPORTED.** A budget-capped `claude-haiku-5-5` proposed 64 executable research policies, forecast 36 pairwise sealed comparisons and ranked the 9 finalists. The model's proposals were valid (64/64) and its forecasts were calibrated (Brier **0.1837**, 95% CI [0.166, 0.2016666666666667]), but **no policy beat the default or the strongest compute-matched control**: every strong arm hit the same sealed ceiling.

## What was asked (frozen before any model call or sealed task)
1. Can a model propose policies that beat the best random policy, the fixed baseline and the strongest compute-matched control on sealed tasks?
2. Is its pairwise forecast better than chance?
3. Does its ranking correlate with sealed performance?

## Results

| Hypothesis | Verdict | Detail |
|---|---|---|
| H1_model_gt_random | **NOT_SUPPORTED** | child-only 0, parent-only 0, p 1 |
| H2_model_gt_fixed | **NOT_SUPPORTED** | child-only 0, parent-only 0, p 1 |
| H3_model_gt_compute_max | **NOT_SUPPORTED** | child-only 0, parent-only 0, p 1 |
| H4_forecast_calibration | **SUPPORTED** | Brier 0.1836666666666667, 95% CI [0.166, 0.2016666666666667] |
| H5_policy_validity | **SUPPORTED** | 1.0 first-pass, 64/64 accepted |
| H6_critic_ranking | **SUPPORTED** | rho 0.639, permutation p 0.0415 |

### Sealed tasks solved (of 144; families A/B/C, 48 each)

| Arm | Policy | Sealed |
|---|---|---|
| model_top | `{"generations":4,"macro_cap":8,"accept":"improve_retain","margin":0.0,"budget":2000,"max_macro_len":8,"order":"insertion"}` | **67** |
| model_top_2 | `{"generations":6,"macro_cap":8,"accept":"improve_retain","margin":0.0,"budget":8000,"max_macro_len":8,"order":"insertion"}` | **67** |
| model_top_3 | `{"generations":3,"macro_cap":4,"accept":"margin","margin":0.03,"budget":4000,"max_macro_len":6,"order":"shortest"}` | **62** |
| model_top_4 | `{"generations":5,"macro_cap":6,"accept":"improve","margin":0.0,"budget":4000,"max_macro_len":6,"order":"shortest"}` | **67** |
| random_best | `{"generations":6,"macro_cap":8,"accept":"margin","margin":0.0,"budget":2000,"max_macro_len":6,"order":"insertion"}` | **67** |
| grid_best | `{"generations":2,"macro_cap":12,"accept":"improve","margin":0.03,"budget":2000,"max_macro_len":4,"order":"shortest"}` | **60** |
| fixed | `{"generations":4,"macro_cap":8,"accept":"improve_retain","margin":0.0,"budget":2000,"max_macro_len":8,"order":"insertion"}` | **67** |
| compute2x | `{"generations":4,"macro_cap":8,"accept":"improve_retain","margin":0.0,"budget":4000,"max_macro_len":8,"order":"insertion"}` | **67** |
| compute_max | `{"generations":6,"macro_cap":16,"accept":"improve_retain","margin":0.0,"budget":8000,"max_macro_len":8,"order":"insertion"}` | **67** |

Primary `model_top` per family: **A 19/48 · B 17/48 · C 31/48**.

## What this means

The model converged on the default policy as its best proposal (F01 is exactly the fixed baseline). On this constructed domain every competent arm reaches the same **67/144** ceiling, so there are no discordant pairs for McNemar and the gating hypotheses cannot be supported. This is a **negative result about the policy space**, not about the model: the model's policies were all executable and its judgment carried signal (Brier 0.1837; critic rho 0.639, p 0.0415), but the domain does not reward the differences it proposed.

The useful next experiment is a domain where policy choices change the reachable set (deeper compositions, graph/rule families, or a held-out family with a different primitive set), with the same controls.

## Budget, penny for penny

- Model: `claude-haiku-5-5` · **47 settled calls** · **$0.008071** estimated of a **$5.60** hard cap.
- Ledger: `E239_API_LEDGER.jsonl` (every reserve and settle; refused calls would be recorded and are not billed).
- Cost basis: returned token counts × published list prices; **not provider billing**.
- A key-test call before the freeze cost **$0.000027** and is preserved in `E239_API_LEDGER_PREFLIGHT.jsonl`.
- Failed schema attempts (API 400, unsupported `maxItems`/`minimum`) settled at **$0.00** and are in the ledger; they are disclosed as the reason for the final schema.

## Ordering and governance

All model outputs were written and hashed (`E239_MODEL_OUTPUTS_COMMITMENT.json`) **before** the first sealed task. The model saw only development evidence; sealed tasks and sealed results were never in a prompt. The model is data, never authority: a policy only runs because the deterministic runner accepts it.

## Evidence

Signed bundle with the preregistration, revealed salts, full run report, every sealed witness, the model outputs and commitment, the API ledger, the model raw log and the standalone verifier. The verifier re-applies every published witness and recomputes every contrast and the Brier score; it does not re-run the learner (engine source withheld).

## Limits
- constructed string domain; no natural-language or scientific benchmark
- one model (claude-haiku-5-5), one temperature/effort setting, one run
- policy space is human-designed; the model selects within it, it does not write the engine
- sealed tasks are program-disjoint but from the same generators
- the strongest control uses the same maximum budget; if the model only wins by spending more, it is not a policy improvement
- same team wrote engine, controls and verifier; no external reviewer
- API cost is an estimate from token counts at published list prices, not provider billing
- engine source withheld from the public bundle; the verifier re-applies published witnesses, it does not re-run the search

## Resources
Wall clock **51.69 s**, one host, 0 weights trained, $0.008071 estimated API spend.
