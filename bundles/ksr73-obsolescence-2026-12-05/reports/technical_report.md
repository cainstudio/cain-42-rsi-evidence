# KSR-73 — Obsolescence detection and autonomous repair

**Status: AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

## Primary — FAIL (honest partial repair)

| Policy | Success | Tests/rung | Failed slots |
|---|---:|---:|---:|
| STALE (no repair) | 0.7601 | 1.0355 | 71 |
| **CHANGEPOINT (KSR-73)** | **0.9831** | **1.6566** | **19** |
| DECAY | 0.9865 | 1.6532 | 15 |
| BAYES | 0.9686 | 2.7625 | 32 |
| KSR-72 oracle-known | 1.0000 | 1.3052 | 0 |
| No inheritance | 1.0000 | 4.8922 | 0 |
| Full inheritance | 0.1041 | 1.8959 | 296 |

- Repair effect vs STALE: **+0.2230**, CI [0.1765, 0.2695] → **PASS**.
- Cost vs no-inheritance: **−3.2356** tests/rung, CI [−3.3345, −3.1368] → **PASS**.
- Non-inferiority at margin 0.01: **FAIL** (0.9831 < 0.99; gap 0.0169).
- Detection latency: **1 seed** after the first failed detector.

**The preregistered primary is FAIL.** Change-point repair recovers most of the stale collapse at low cost, but not enough to meet the 1% reliability margin. The 19 remaining failures are preserved.

## Third order — NULL

META selection over DECAY/CHANGEPOINT/BAYES/ORACLE_DRIFT = 0.9304 reward; best fixed DECAY = 0.9704. Third-order selection is **not** beneficial.

## Multilineage — PASS (cost complementarity)

Two specialized lineages (0–29, 30–59) exchange validated detectors:
- best individual: **3.2033** tests/rung
- exchange: **1.6345** tests/rung
- advantage: **−1.5688**, CI [−1.7515, −1.3861] → **PASS**
- success difference −0.0050, CI [−0.0102, +0.0002], within the 0.01 margin.

## What this establishes

- Obsolete inherited detectors can be detected from within-slot failures and repaired in one seed, recovering 0.760 → 0.983 success.
- Multilineage exchange provides a measurable cost complementarity without a material success loss.
- Third-order policy selection does **not** beat the best fixed repair policy.

## What it does not establish

- The 0.99 non-inferiority reliability target: **FAIL**.
- Cross-domain generalization: **NOT_TESTED**.
- Higher-order improvement: **NULL**.
- External reproduction: **0**.
- No AGI, established RSI, or Level E claim.

## Integrity

- Prereg SHA-256: `b177b6ff1246a87c88cc10950c25e88b6485402bf6f7dab5d1cb9019e88f7235`
- Verify: `python3 artifacts/ksr73/verify_offline.py`
