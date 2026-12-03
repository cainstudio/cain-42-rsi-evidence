# E275 — Final report: model-prior active identification (budget-stopped)

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: NOT_SUPPORTED.** The study was stopped by its **$0.70 hard API cap**
after **73/100** planned model requests. The primary block is complete
(50 worlds); the replication block is partial (23/50).
No confirmatory replication is claimed.

## Primary result (50 worlds, complete)

- Model-only mean rule accuracy: **0.7956** (gate 0.82 → **H1 NOT_SUPPORTED**;
  47/50 valid JSON proposals, 0 exact).
- Random-rule baseline **0.5502**; table **0.8137**.
  Model − random = **+0.2455** (H2 SUPPORTED).
- Hybrid exact identification: **50/50** (H3 SUPPORTED).
- Labels: hybrid **31.56** vs pure active **31.34**
  (ratio 1.007; H4 non-inferiority SUPPORTED).
- At 48 labels: hybrid **49/50**, pure **49/50**.
- Pure active identified 50/50; random 49/50.

## Replication prefix (23/50, incomplete)

- Model accuracy **0.7361**; hybrid exact **23/23**;
  hybrid **29.17** vs pure **29.70** labels.
- The prefix also misses the 0.82 model-accuracy gate, so even a completed replication would not
  have rescued H1 at this prompt/model.

## Cost and stop

- Settled **$0.6879** of a **$0.70** cap; 73 requests.
- The cap refused the next request; the run stopped rather than exceed it.
- A concurrent session (E274) used the same Anthropic key; E275 reserved a sub-cap.
- The result was reconstructed from cached responses with **zero new API calls**.

## Hypotheses
| Hypothesis | Verdict |
|---|---|
| H1_model_accuracy | **NOT_SUPPORTED** |
| H2_model_gt_random | **SUPPORTED** |
| H3_hybrid_exact | **SUPPORTED** |
| H4_hybrid_non_inferior | **SUPPORTED** |
| H5_replication | **INCOMPLETE_BUDGET** |
| H6_exactness | **SUPPORTED** |
| H7_cost | **NOT_SUPPORTED** |
| H8_checkpoint_resume | **SUPPORTED** |
| H9_external_review | **BLOCKED** |

## What this shows
The model's approximate rule is much better than a random rule and can be integrated as a query
prior without sacrificing exactness: the hybrid identified every completed world exactly and was
non-inferior to pure active. It did **not** reach the preregistered 0.82 accuracy gate, and the
budget stopped the replication. The exactness result is deterministic; the model is never the
authority.

## Limits
- constructed noise-free DNF; 8 features, 3 terms of 3 literals, one negation
- one model family (claude-sonnet-5-5), one prompt; model output is parsed as data only
- 50 sealed worlds per salt; 100 total; 20 seed labels and a 100-label budget
- non-inferiority is not an efficiency claim; the paired efficiency result is reported descriptively
- external reviewer NOT OBTAINED; same team wrote worlds, prompt, policy and verifier
- no third-party audit; no model weights trained; not general intelligence
- the run was stopped by its $0.70 cap after 65 of 100 planned requests; the replication salt is incomplete and no confirmatory replication is claimed
