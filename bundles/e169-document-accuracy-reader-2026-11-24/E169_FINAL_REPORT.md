# E169 — Document-accuracy acceptance: the first accepted, replicated reader improvement

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## The result
The E168 RSI accepted nothing because its acceptance endpoint was final choice quality, which saturated. E169
changed the endpoint to **document accuracy**, doubled development tasks to 12/domain, used 24 sealed tasks/domain
(n=72), and added a quality non-inferiority guard. The RSI then **accepted a reader genome** and the improvement
survived a fresh salt.

| Endpoint | Confirmatory | Fresh-salt replication |
|---|---|---|
| Sealed quality, accepted reader − frozen reader | **+0.0303** (95% CI 0.0048..0.0558, p 0.0113, 6W/0L) | **+0.0381** (95% CI 0.0053..0.0708, p 0.0130, 6W/0L) |
| Sealed document accuracy, accepted − frozen | **+0.0648** (0.0319..0.0977, p 7e-05) | **+0.0880** (0.0501..0.1258, p <1e-4) |
| vs the 2×-budget frozen researcher | +0.2880 | +0.3239 |
| vs the fixed reading library | +0.1754 | +0.1966 |

**Acceptance:** the candidate improved held-out document accuracy by **+0.1806** (0.0911..0.2700, p 8.9e-05, n 72)
with a quality non-inferiority guard of **+0.0501** (0.0066..0.0935). It was accepted in generation 1.

## The limits, stated in the same place
- **H7 NOT_SUPPORTED**: quality gains were G **+0.0605**, H **0.0000 (tied)**, I **+0.0420**. Document accuracy was
  positive in all three (G +0.125, H +0.028/+0.042, I +0.042/+0.097).
- **H11 CONTRADICTED**: the accepted reader **does not beat the strongest single component** (R_rsi − max(R0, P2_lib,
  P_search) = **−0.0011** pooled). It improves on its frozen parent; it does not dominate an oracle per-task max.
- **H9 NOT_SUPPORTED**: the second-order proposer Q1 did not produce a higher dev document gain than Q0
  (Q1 0.0139 vs Q0 0.0278) and was not accepted. **No compounding**: generation 2 was rejected.
- **No external reviewer.** The accepted candidate is `PROMOTE_EXPERIMENTAL`, **not** a general RSI claim. The
  owner's rule (external review before RSI promotion) is not met.
- Constructed documents; same team wrote the reader, proposer, evaluator and verifier; one host; API cost is an
  estimate.

## Pre-registered verdicts
| H | Claim | Verdict |
|---|---|---|
| H1 | accepted reader beats frozen reader on sealed quality | **SUPPORTED**, replicated |
| H2 | accepted reader beats frozen reader on sealed document accuracy | **SUPPORTED**, replicated |
| H3 | beats the 2×-budget search | **SUPPORTED** |
| H4 | beats the random-edit reader | **SUPPORTED** |
| H5 | the document-accuracy acceptance accepts a candidate | **SUPPORTED** |
| H6 | beats the fixed library | **SUPPORTED** |
| H7 | quality positive in G/H/I | **NOT_SUPPORTED** (H tied) |
| H8 | anchors retained | **SUPPORTED** |
| H9 | Q1 second-order proposer beats Q0 | **NOT_SUPPORTED** |
| H10 | fresh-salt replication | **SUPPORTED** |
| H11 | beats the strongest component | **CONTRADICTED** |
| H12 | verifier reproduces | PASS |
| H13 | governance | PENDING |

## Five verdicts
| Dimension | Verdict |
|---|---|
| Engineering | **COMPLETE** |
| RSI (reader genome) | **BOUNDED_POSITIVE** — first accepted, sealed and replicated; not a general RSI claim |
| Generalization | **PARTIAL** — G and I positive, H tied on quality; document accuracy positive in all three |
| Capability accumulation | **NOT_ESTABLISHED** — no compounding; G2 rejected |
| Independent credibility | **PARTIAL** — fresh-salt replication; no third party |

## What it establishes
1. The E168 failure was an **endpoint** failure: document accuracy accepts a reader improvement that final-quality
   acceptance could not see (the E168 candidate had +0.046 quality, p 0.086, n 18; E169 accepted at n 72).
2. The accepted reader's sealed quality gain is **real, replicated and small** (+0.030 / +0.038), and its document
   accuracy gain is larger (+0.065 / +0.088).
3. The gain is **not** a general RSI result: it does not beat the strongest component, the H family is tied, and it
   does not compound across generations.
4. External review is still missing; promotion beyond `EXPERIMENTAL` is not justified.

## What E170+ should do
1. Test whether the accepted genome can be **compounded** (a second generation that beats it, not just reproduces it).
2. Use a **family-balanced** acceptance that prevents the H tie (H is popular-science wording).
3. Obtain an external reviewer before any RSI promotion.
4. Keep the reader evidence and the RSI evidence separate on every surface.

## Compute
claude-haiku-5-5; 2,648 settled calls; **$3.3444** estimated of a $4.00 E169 cap; 0 weights trained; 0 cloud models
other than the governed reader/proposer tasks.
