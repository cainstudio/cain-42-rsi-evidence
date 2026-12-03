# E250 — Final report: checkpointed non-LLM synthesis + trace-driven model

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: NOT_SUPPORTED.** A non-LLM program-synthesis loop over a graph-edge DSL, with **checkpoints written before every model call** and **execution traces/counterfactuals** supplied to the model, was sealed on 16 fresh worlds.

## Sealed score
| Arm | Sealed |
|---|---|
| G0 | **0.6885** |
| final | **0.6922** |
| compute48 | **0.6917** |
| random | **0.6682** |

## Hypotheses
| Hypothesis | Verdict |
|---|---|
| H1_synth_gt_G0 | **NOT_SUPPORTED** |
| H2_gt_compute | **NOT_SUPPORTED** |
| H3_gt_random | **SUPPORTED** |
| H4_checkpoints | **SUPPORTED** |
| H5_external_review | **BLOCKED** |

The final program **{'kind': 'hybrid', 'param': 2.0}** beat random but not G0 (0.6885 vs 0.6922) or the compute-matched 48 (0.6917). The difference is small and not significant. Checkpointing and reload verification passed (H4); the external reviewer is **NOT OBTAINED** (H5 BLOCKED).

## What is new and real
1. **Checkpoint before every model call:** `checkpoints/gen{0..3}/` hold candidates, scores, best and a hash chain; the verifier reloads and checks them.
2. **Traces, not scalars:** the model received per-world score/conditional arrays, chosen bits and accuracy; it proposed DSL programs from that evidence.
3. **Non-LLM synthesis:** the DSL includes conditional-information and diversity policies, not just the G0 heuristic.
4. **External reviewer:** invitation kit published; status **NOT_OBTAINED**, gate **BLOCKED**.

## Resources
3 settled calls, $0.039954, wall 93.17 s.

## Limits
- constructed graph property task; 12 dev + 16 sealed worlds
- one model; 24 trace calls at most; DSL is human-designed
- external reviewer NOT OBTAINED; gate BLOCKED
- same team; no third-party audit
- negative results preserved
