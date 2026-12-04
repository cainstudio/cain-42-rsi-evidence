# ACT-1 — activation on real production traffic (OMEGA seal pending)

**Verdict: ACTIVATION_NOT_SUPPORTED** · AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL
**External review: NOT OBTAINED · independent reproductions: 0 · 0 model calls.**

## Question
A sealed search capability is not a capability until it is **activated**. ACT-1 takes the frozen DNF search
operator from GENESIS-2 and applies it to **real HTTP traffic** on this host: learn a small rule over seven
request-shape bits to predict `status >= 400` on 2026-11-28, admit it only if it clears an F1 floor on a
disjoint sample of the same day, then score it once on the **next day** (2026-11-29). Every read goes through
the production `MCPTransparentInterceptor` with a **single-use JIT permit**; `ip_hash` is never selected.

## Result — the gate refused the capability
| split | rows | precision | recall | F1 |
|---|---|---|---|---|
| verify (admission) | 20000 | 0.1871 | 0.1957 | **0.1913** |
| sealed, *if forced* | 40000 | 0.1198 | 0.5135 | **0.1943** |
| best single literal | 40000 | 0.0928 | 0.2843 | 0.1399 |
| majority | 40000 | 0 | 0 | 0 |

The verify F1 **0.1913** is below the preregistered **0.2** floor, so the capability was
**refused and not applied**. The sealed score is reported only for transparency; it is not an achieved capability.

## What this establishes
- The frozen operator **does** learn a signal on real traffic (F1 ≈ 0.19 vs 0 for the majority and
  0.14 for the best single literal), but it is **too weak for the
  floor**, and the governed path refused it — which is the correct behaviour, recorded rather than hidden.
- Governance held on real data: single-use permits, replay refused, unlisted tool refused, `ip_hash` never read.

## Rule (refused)
`[[[0, 1]], [[2, 1], [4, -1]], [[4, -1], [5, -1]], [[4, -1], [6, 1]]]`

## Reproduce
```
python3 -m cain.activation_real.run
python3 -I clawx-site/evidence/act1-real-activation-2026-11-29/verify_act1_offline.py clawx-site/evidence/act1-real-activation-2026-11-29
```

## Limits
- This host's production traffic, not a customer's data; one temporal split; a ~6% positive class, so F1 is the
  reported metric and accuracy is misleading.
- Request-shape features only; `status` is the label and is never a feature.
- The operator is frozen from GENESIS-2; this measures **activation**, not invention.
