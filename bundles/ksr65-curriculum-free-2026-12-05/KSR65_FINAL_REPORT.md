# KSR-65 — Cross-mechanism recursive intelligence compounding

**Status: AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

## Verdict

**Primary (C2, shifted 5-regime generator): CHAIN − FIXED_COMBINATION = +0.0064**
(95% CI [-0.0230, +0.0358], MDE80 0.0416)
→ **NULL**.

**C1 (in-distribution 4-regime generator): CHAIN − FIXED_COMBINATION = -0.0417**
(95% CI [-0.0788, -0.0047], MDE80 0.0524)
→ **UNDERPOWERED**.

Primary gate order: MDE80 first; then effect ≥ 0.05; then CI lower > 0.

## What was built

One unified regime–program–representation world with three interacting branches:

- **A adaptation:** HMM forward filter, learned persistence, change detection, online value table.
- **B synthesis:** learned actions `mix` / `add`, plus composition search over inherited actions.
- **C representation:** per-block generative models, dynamic routing, and an ensemble of block posteriors.

The chain runs 5 generations, inherits discovered structure, evaluates 12 candidates per generation on two dev validation streams, promotes only positive-CI gains, and selects the best archived generation on a fresh dev validation pair. The strongest static combination is refit on pooled dev and frozen.

## Arm means (held-out score)

| Arm | C1 | C2 |
|---|---:|---:|
| CHAIN | 0.7206 | 0.6845 |
| RESET | 0.5942 | 0.4901 |
| NO_META | 0.7410 | 0.7020 |
| RANDOM_COMMITTED | 0.5253 | 0.4866 |
| INHERIT_ONLY | 0.5097 | 0.4059 |
| FIXED_COMBINATION | 0.7624 | 0.6782 |
| FIXED_ADAPTATION | 0.5459 | 0.4604 |
| FIXED_SYNTHESIS | 0.7605 | 0.6756 |
| FIXED_REPRESENTATION | 0.5449 | 0.4597 |
| ADAPTIVE_ONLY | 0.5459 | 0.4604 |
| SYNTHESIS_ONLY | 0.7605 | 0.6756 |
| REPRESENTATION_ONLY | 0.5449 | 0.4597 |
| ORACLE | 0.8374 | 0.8682 |

Oracle gap on C2: +0.1836.

## Factorial A/B/C (C2 interactions)

| Term | Mean | 95% CI | MDE80 | Status |
|---|---:|---|---:|---|
| AB | +0.0051 | [-0.0031, +0.0133] | 0.0116 | NULL |
| AC | +0.0339 | [+0.0162, +0.0517] | 0.0251 | NULL |
| BC | +0.0188 | [-0.0025, +0.0401] | 0.0301 | NULL |
| ABC | +0.0338 | [+0.0134, +0.0542] | 0.0288 | NULL |

No interaction is credited unless its CI excludes zero and MDE80 ≤ 0.05.

## Per-generation contributions (C2)

| Generation | Contribution | 95% CI | Positive |
|---|---:|---|---|
| G1 | +0.1411 | [+0.0945, +0.1878] | True |
| G2 | +0.0713 | [+0.0410, +0.1016] | True |
| G3 | +0.0248 | [-0.0126, +0.0623] | True |
| G4 | +0.0323 | [+0.0099, +0.0546] | True |
| G5 | +0.0271 | [+0.0081, +0.0461] | True |

Contribution slope: **-0.0267**
(95% CI [-0.0369, -0.0166])
→ **declining**. A flat or declining curve is preserved.

## Gates

| Gate | Status |
|---|---|
| G0 | PASS |
| G1 | PARTIAL |
| G2 | PASS |
| G3 | PARTIAL |
| G4 | NULL |
| G5 | PASS |
| G6 | PARTIAL |
| G7 | PASS |
| G8 | FAIL |
| G9 | PASS |
| G10 | PARTIAL |
| G11 | BLOCKED |

## Honest limits

- Constructed generators; C2 is a shifted generator but the chain re-fits on C2 dev. G10 is PARTIAL; zero-shot transfer is not established.
- The fixed combination is the strongest static configuration of the **validated** KSR-46/52/64 mechanisms. It does not include the KSR-65 discoveries (ensemble router, composition), by design.
- The pilot (2 seeds) is disclosed and is not confirmatory.
- Multiple comparisons: the primary is a single preregistered contrast; the secondary family uses Holm correction.
- External reproduction is **0**. The independent evaluator re-implements the world/reward/oracle and the primary paired arithmetic; it does **not** independently reproduce the full CHAIN policy. G11 is BLOCKED.
- No AGI, established RSI, or Level E claim.

## Integrity

- Prereg SHA-256: `09016b44675da7e57fa24c22b6d6c3252be329ddb8a25c07f7b3a3bddeb7631a`
- Salt commitment: `b5edcee2401f9b08cbd7922931934c24c548d7c6b66f90c7ab8b02a623c84c3b`
- Verify: `python3 artifacts/ksr65/verify_offline.py`
- Negative and null results are preserved in `KSR65_FAILURE_MEMORY.json`.
