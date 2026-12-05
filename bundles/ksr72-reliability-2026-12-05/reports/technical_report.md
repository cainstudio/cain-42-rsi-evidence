# KSR-72 — Reliability-preserving recursive research selection

**Status: AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

## Primary result — PASS

| Policy | Success | Tests/rung | Failed slots |
|---|---:|---:|---:|
| KSR-71 inherited | 0.9853 | 2.1064 | 29 |
| **CONFIDENCE (KSR-72)** | **1.0000** | **2.2084** | **0** |
| Context reset | 0.9807 | 2.3956 | 37 |
| No inheritance | 1.0000 | 4.7324 | 0 |
| Full inheritance | 0.0965 | 1.9035 | 296 |
| Compute-matched flat | 0.2220 | 2.0000 | 296 |

- **Non-inferiority:** CONFIDENCE − NO_INH success = 0.0000, CI [0.0000, 0.0000], margin 0.01 → **PASS**.
- **Cost superiority:** CONFIDENCE − NO_INH tests = **−2.5240**, CI [−2.6980, −2.3499] → **PASS**.
- KSR-71 baseline: success −0.0147, CI [−0.0209, −0.0085] → **fails the 0.01 margin**.
- The reliability rule converts KSR-71's failed slots into success/no-headroom slots; **no new slot is relabelled as earned**.

## Third order — NULL

META2 (selects greedy vs UCB meta-rules) = 0.989 success / 2.2025 tests; META = 0.989 / 2.2425.
No third-order advantage. No higher-order claim.

## KSR-71 sealed integrity caveat

The KSR-71 sealed bundle reports **39/39**. The current verifier reproduces **36/39**; the three failures are **manifest file set**, **manifest hashes**, and **Merkle root**. The KSR-71 clean artifact registry reproduces **411/500** and the raw rows reproduce; the sealed hash is therefore treated as **not independently verified** and G0/G1 are **PARTIAL**. This does not change the KSR-72 trade-off result, which is computed from the clean artifact data.

## What this establishes

- On the same controlled harder-condition world, a confidence-gated inheritance policy **recovers the 1.45-point success gap** of KSR-71 while retaining a **2.52-test/rung** advantage over no-inheritance.
- The KSR-71 registry remains **411/500** (55 invalid, 26 failed, 8 declined). Reliability gains do not manufacture earned rungs.
- Full/unfiltered inheritance collapses to 0.0965 success; compute-matched flat search to 0.2220. The reliability rule is isolated by ablation.

## What this does not establish

- Multilineage complementarity: **NOT_TESTED** (separate preregistered run required).
- General cross-domain transfer: **NOT_ESTABLISHED** (controlled simulator).
- Autonomous research selection superiority: **PARTIAL** (META below the best fixed arm).
- Higher-order improvement: **NULL**.
- External reproduction: **0**. Internal recomputation is not external reproduction.
- No AGI, established RSI, or Level E claim.

## Integrity

- Prereg SHA-256: `a344099470ae2d76eb4a4c0499f5e59b40dc3fac54456a39b5300fb5e47a9c60`
- KSR-71 Merkle: `4ce16723c1d6ee70f188016de340a86710655f00f1c988f15269f6b539725807`
- Verify: `python3 artifacts/ksr72/verify_offline.py`
