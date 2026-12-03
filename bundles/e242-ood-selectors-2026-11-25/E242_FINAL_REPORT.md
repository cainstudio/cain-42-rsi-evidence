# E242 — Final report: out-of-distribution selector transfer

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: NOT_SUPPORTED.** A budget-capped `claude-haiku-5-5` wrote **32 safe selector functions**; all 32 passed the static allowlist and the restricted subprocess. The selectors chose which macro-abstractions the learner kept, and the libraries were evaluated on **144 sealed tasks at depth 4 / 24,000 candidates** — the setting where a library can change the reachable set. The primary selector solved **61/144**.

## What was asked (frozen before any model call or sealed task)
1. Can selector code developed on A/B and sealed on D/E/F beat the reference selector, a primitive search and the strongest compute-matched control?
2. Is the code safe under a static allowlist and a restricted subprocess?
3. Does it beat the strongest E239 parameter policy at the same sealed budget?

## Results

| Hypothesis | Verdict | Detail |
|---|---|---|
| H1_ood_gt_reference | **NOT_SUPPORTED** | child-only 0, parent-only 0, p 1 |
| H2_ood_gt_primitives | **NOT_SUPPORTED** | child-only 2, parent-only 3, p 0.812 |
| H3_ood_gt_compute_max | **NOT_SUPPORTED** | child-only 1, parent-only 27, p 1 |
| H4_selector_validity | **SUPPORTED** | 24/32 valid |
| H5_ood_gt_e241 | **NOT_SUPPORTED** | child-only 0, parent-only 0, p 1 |

### Sealed tasks solved (of 144; A/B/C at depth 4)

| Arm | Selector | Sealed |
|---|---|---|
| model_top | by_allowed_prims | **61** |
| model_top_2 | by_allowed_prims | **61** |
| model_top_3 | by_allowed_prims | **61** |
| model_top_4 | by_allowed_prims_seeded | **61** |
| reference | reference | **61** |
| random_library | random | **56** |
| primitives_d4 | none | **62** |
| primitives_d6_60k | none | **87** |
| parameter_best | E239 parameter policy | **80** |
| e241_selector | E241 winner (frozen) | **61** |

Primary per family: **D 11/48 · E 32/48 · F 18/48**.

## What this means

The model wrote valid, sandbox-safe selectors. Whether that is an improvement depends on the sealed contrasts above; the browser-verifiable record is the authority, not this paragraph. The code is withheld; its SHA-256, the selected macro libraries and every witness are published, so the verifier can re-apply the result without the source.

## Budget, penny for penny

- Model `claude-haiku-5-5` · **7 settled calls** · **$0.003569** of a **$5.40** cap.
- Ledger `E242_API_LEDGER.jsonl`; every reserve and settle; refused calls would be recorded and are not billed.
- Cost is estimated from returned token counts at published list prices, **not provider billing**.

## Ordering and governance

Every selector was committed by SHA-256 before the first sealed task (`E242_MODEL_OUTPUTS_COMMITMENT.json`). The model saw only development evidence. The code is data, never authority: it runs only after the allowlist and subprocess accept it, and it can only choose macros.

## Limits
- constructed string families; D/E/F share the generator family with A/B
- one model (claude-haiku-5-5), one effort setting, one run; 24 selectors
- selector code withheld; SHA-256, macro libraries and witnesses published
- the strongest control is depth 6 / 60,000 candidates; a win only by spending more is not a selector improvement
- the verifier re-applies witnesses; it does not re-run the selector or the search
- same team wrote engine, controls and verifier; no external reviewer
- API cost is an estimate from token counts at published list prices, not billing

## Resources
Wall **193.67 s**, one host, 0 weights trained, $0.003569 estimated API spend.
