# E249 — Final report: sonnet code policies on a third action grammar

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: NOT_SUPPORTED.** Two lineages × five generations of sonnet-written graph-edge-query policies were run at equal 48-candidate compute per generation. No generation beat the best prior candidate. Sealed final **0.6570** vs G0 **0.6620**, compute-matched **0.6570**, random **0.6435**.

## Hypotheses
| Hypothesis | Verdict |
|---|---|
| H1_gt_best_prior | **NOT_SUPPORTED** |
| H2_gt_compute_matched | **NOT_SUPPORTED** |
| H3_gt_random | **NOT_SUPPORTED** |
| H4_code_validity | **SUPPORTED** |
| H5_promotion_rule | **SUPPORTED** |

## Spend and deviations
- 292 settled calls, **$2.538736** of a **$5.79** cap.
- **D1:** the first 10-lineage campaign hit the 1-hour wall clock after 199 calls ($1.7534) with no checkpoint and no saved code; it produced no result. The run was re-frozen with 2 lineages (same salt, hypotheses, compute rule and sealed procedure). The wasted spend is in the ledger, not hidden.

## Design
5-node graph, 10 undirected edges, choose 3, predict a hidden property (triangle / connected / isolated). G0 = max-score. Each generation: 32 sonnet policies + 16 variants = 48 candidates, evaluated on 9 development worlds; promotion only if the generation best beats the **best of all prior candidates**. Compute-matched control = best of 48 variants. 16 sealed worlds per lineage (32 total). Model `claude-sonnet-5-5`.

## What this means
The model wrote valid policies (H4) and the compute-matched successor rule was obeyed (H5). It did **not** beat G0, the compute-matched control, or random. This is the third negative code-policy result (E241, E247, E249) and the strongest evidence yet that **prompted code policies are not an RSI mechanism** on these constructed action tasks without a better learning signal.

## External reviewer
**NOT OBTAINED.** Gate BLOCKED; kit published.

## Limits
- constructed graph property task; 9 dev + 16 sealed worlds per lineage
- one model, six lineages, 240 model calls if completed
- code withheld; SHA-256 and per-world results published
- external reviewer NOT OBTAINED
- same team; no third-party audit
