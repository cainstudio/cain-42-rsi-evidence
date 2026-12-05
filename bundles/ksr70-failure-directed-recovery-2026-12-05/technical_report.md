# KSR-70 — failure-directed recursive intelligence

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

## Result

**187/200 earned.** 100 inherited from KSR-68, 5 from KSR-69, 2 recovered search-budget slots, and 80/80 new headroom-controlled slots.

- Not earned: **13** — 9 INVALID_NO_HEADROOM and 4 correctly declined.
- New gross gain: **44.048**; new cost **1.672**; new net **42.376**.
- External reproduction: **0**.

## Forensic diagnosis

Most KSR-69 failures were not capability failures. The frozen first-order improver already found the target feature, so the rung had no second-order headroom. Those 9 slots are now **INVALID_NO_HEADROOM**, not earned. The genuine failures were the two conjunctive slots with a feature at index 8; both were recovered on fresh data with a 10-feature budget.

## Second-order controls

| Contrast | Mean | 95% CI | MDE80 | Status |
|---|---:|---|---:|---|
| CHAIN_vs_FIRST_ORDER | +0.3503 | [+0.3496, +0.3510] | 0.0010 | CONFIRMED |
| CHAIN_vs_RANDOM_FEATURE | +0.3301 | [+0.3261, +0.3342] | 0.0058 | CONFIRMED |
| CHAIN_vs_COMPUTE_MATCHED | +0.3505 | [+0.3498, +0.3512] | 0.0010 | CONFIRMED |

## Compounding loop

Inherited validated detectors reduce feature search from **3.80** to **1.01 tests per rung** over ten generations; net value per rung rises from **0.5120** to **0.5399**. The no-inheritance control stays near **3.46 tests**. Compounding status: **PASS** on the preregistered one-test research-cost threshold.

This is **research-efficiency compounding**, not object-level capability compounding. Gross value per rung is fixed; the improvement is in the cost of discovering the next rung.

## Honesty

- The 200 target is **not claimed**.
- 9 KSR-69 slots are invalid no-headroom tests, not earned capabilities.
- 4 slots were correctly declined and remain declined.
- The KSR-68 NO_FILTER contrast is +0.000142 (p=0.647, INFORMATIVE_NULL); the +0.0302 value is CHAIN_vs_NO_FILTER_TRANSFER. They are distinct.
- The D/F/E consolidation and strict cross-substrate lines are separate and not merged.
- External reproduction remains 0.

## Artifacts

- `artifacts/ksr70_failure_directed/` — canonical registry, diagnosis, recoveries, compounding, controls, cost.
- sealed bundle: `clawx-site/evidence/ksr70-failure-directed-2026-12-05/`
- verifier: `cain/ksr70/verify_offline.py`

**External reproduction: NONE. Model calls: 0.**
