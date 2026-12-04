# E244 — Final report: a different primitive interface, model-written combined policy

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: NOT_SUPPORTED.** The representation changed: integer vectors mod 101 with twelve arithmetic/permutation primitives, not strings. A funded `claude-haiku-5-5` wrote **20 combined policies** that choose both macros and search. **8/20 were valid**; the valid ones did not beat primitive search.

## Results (30 sealed tasks)

| Arm | Sealed /30 |
|---|---|
| model_top | **10** |
| model_top_2 | **8** |
| model_top_3 | **8** |
| model_top_4 | **8** |
| reference | **8** |
| fixed | **8** |
| primitives_d4 | **11** |
| primitives_d6_60k | **12** |
| random_policy | **9** |

| Hypothesis | Verdict | Detail |
|---|---|---|
| H1_model_gt_reference | **NOT_SUPPORTED** | 2–0, p 0.25 |
| H2_model_gt_primitives | **NOT_SUPPORTED** | 0–1, p 1 |
| H3_model_gt_compute_max | **NOT_SUPPORTED** | 0–2, p 1 |
| H5_model_gt_fixed | **NOT_SUPPORTED** | 2–0, p 0.25 |
| H4_policy_validity | **NOT_SUPPORTED** | 8/20 valid |

The strongest control was primitive search at depth 6 / 60,000 candidates: **12/30**, three above the model's best (10/30). The model's code did not survive the interface change: most proposals used an operation outside the allowlist or returned a list instead of the required object.

## Budget, penny for penny
- `claude-haiku-5-5` · **11 settled calls** · **$0.009541** of **$5.20**.
- Ledger `E244_API_LEDGER.jsonl`; cost is an estimate from token counts, not billing.
- One failed first attempt (20 policies, 0 valid) preceded the run; its outputs were overwritten and are recorded in the raw log.

## Limits
- constructed integer domain; 30 sealed tasks
- one model, one run; 20 policies
- DGP is the E186 generator; the policy chooses macros/search only
- code withheld; witnesses published
- same team; no external reviewer
- API cost is an estimate, not billing

## Resources
Wall **62.22 s**, one host, 0 weights trained.
