# E247 — Final report: code policies, two environments, compute-matched successor

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: NOT_SUPPORTED.** Three generations of model-written action policies were evaluated on a **nonlinear/discrete SCM** and a **DNF rule-learning environment**. No generation beat the best of all prior candidates at equal 16-candidate compute, so nothing was promoted. The final champion is the **frozen G0 reference** (sealed 0.8588); the compute-matched control 0.8472; random 0.8196.

## Sealed score (higher is better; 12 SCM + 12 rule worlds)

| Arm | Sealed |
|---|---|
| G0 | **0.8588** |
| final | **0.8588** |
| compute16 | **0.8472** |
| random | **0.8196** |
| G1 | **0.8588** |
| G2 | **0.8588** |
| G3 | **0.8588** |

## Hypotheses
| Hypothesis | Verdict | Detail |
|---|---|---|
| H1_gt_best_prior | **NOT_SUPPORTED** | 0.0 |
| H2_gt_compute_matched | **NOT_SUPPORTED** | 0.011605902777777769 |
| H3_gt_random | **SUPPORTED** | 0.03912326388888887 |
| H4_code_validity | **SUPPORTED** | 36 |
| H5_promotion_rule | **SUPPORTED** |  |

## Generations (equal 16-candidate compute each)
- G1: best dev 0.8513, promoted **False**
- G2: best dev 0.8513, promoted **False**
- G3: best dev 0.8513, promoted **False**

## What this means
The model wrote valid policies (H4) and the implementation followed the compute-matched successor rule (H5), but the policies did **not** improve over the strongest predecessor. This is the demanded honest test: a code-level RSI candidate that fails against G0 and a compute-matched control is **not** promoted. H3 (vs random) passed, which is the weakest possible positive and is not an RSI claim.

## External reviewer
**NOT OBTAINED.** Status `NOT_OBTAINED`; a reviewer kit is published. This gate is **BLOCKED**, not passed.

## Resources
Wall **312.04 s**, 12 settled model calls, $0.003264 estimated API spend, one host.

## Limits
- constructed environments; 8 dev + 12 sealed worlds each
- one model, one run; 36 model policies across 3 generations
- code withheld; SHA-256 and per-world results published
- the external reviewer is BLOCKED, not claimed
- same team wrote environments, policies and verifier
- negative results are published unchanged
