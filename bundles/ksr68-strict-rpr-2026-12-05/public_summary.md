# KSR-68 — Rung-by-rung recursive compounding

**Status: AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

## Verdict

**Fully earned rungs: 1 / 100** (baseline 1 + new 0); **partial: 2**; attempted 5.
Only rungs that passed the fresh-salt gain, retention guard, cost gate and control check count as fully earned.
A rung earned on only some seeds is PARTIAL, not earned.

| Gate | Status |
|---|---|
| R0 | PASS |
| R1 | PASS |
| R2 | PARTIAL |
| R3 | INERT |
| R4 | NULL |
| R5 | NULL |
| R6 | PARTIAL |
| R7 | BLOCKED |

## Rungs

| Rung | Status | Family | Mechanism | Earned seeds | Fresh gain |
|---|---|---|---|---|---|
| 1 | EARNED_BASELINE | declared strong RPR baseline for the pilot (KSR-65-style ensemble + mix/add; no composition) | — | — | — |
| 2 | PARTIAL | 2 | compose:compose(add,mix), router:dynamic | 1/8 | +0.0294 |
| 3 | UNEARNED | 3 | compose:compose(add,mix) | 0/8 | +0.0015 |
| 4 | UNEARNED | 4 | online_table, router:dynamic | 0/8 | +0.0027 |
| 5 | PARTIAL | 1 | router:ensemble | 1/8 | +0.0332 |

The remaining 95 slots are **NOT ATTEMPTED** under this compute budget.
They are not earned and are not counted.

## Second-order improver

- Conclusion: **INERT**.
- META − STATIC earned rungs: -0.250
  (CI [-0.637, +0.137]).
- META − STATIC gain per 1k: -0.0174.
If the conclusion is INERT, the second-order improver failed its own downstream test and is not credited.

## Negative transfer

- META negative-transfer events: 0.00 per seed.
- NO_GUARD negative-transfer events: 0.00 per seed.
- Guard contrast (META − NO_GUARD): +0.00
  (CI [+0.00, +0.00]).

## Cost

- Total candidate-mission units: 5160.
- Mean gain per 1000 evaluations: 0.0352.
- Cost gate: gain per 1k ≥ 0.01.
- Model calls: 0. No monetary cost is hidden behind final evaluation.

## Honest limits

- 100 rungs were not attempted; the 100-slot registry records the compute blocker. The target is 100 *earned* rungs, not 100 labels.
- The 8-seed campaign is small; MDEs are reported and a null is not upgraded to a pass.
- Causal discovery is a paired A/B rung test, not a full causal graph.
- External reproduction remains 0 (R7 BLOCKED).
- No AGI, established RSI, or Level E claim.

## Integrity

- Prereg SHA-256: `c0fbf5f10ddf4148de282a098d7aa010fdb988595ef9dd7f8f17881e298ea52b`
- Verify: `python3 artifacts/ksr68/verify_offline.py`
