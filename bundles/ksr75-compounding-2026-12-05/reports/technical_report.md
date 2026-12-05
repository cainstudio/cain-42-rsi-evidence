# KSR-75 — 20-generation recursive compounding: primary FAIL

**Status: AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

## Verdict

The chain is **reliable and has a negative within-run test slope**, but it does **not beat the frozen KSR-74 adaptive selector** on cost. The primary gate is **FAIL**.

| Arm | Success | Tests/rung | Slope |
|---|---:|---:|---:|
| **CHAIN** | 0.9960 | 3.5555 | −0.09995 |
| FROZEN KSR-74 | 0.9918 | **3.5540** | −0.06717 |
| Proactive audit | 1.0000 | 4.7542 | −0.11167 |
| No inheritance | 1.0000 | 5.5507 | +0.06726 |
| Reset | 1.0000 | 7.4915 | +0.05798 |
| First order | 0.4875 | 5.0000 | 0 |
| Compute matched | 0.2340 | 3.0000 | 0 |
| Random inheritance | 1.0000 | 5.2678 | +0.06172 |
| Second-order no inherit | 1.0000 | 5.9370 | +0.07144 |

- Reliability: CHAIN − NO_INH success = −0.004, non-inferior at margin 0.02 → **PASS**.
- Cost: CHAIN − FROZEN tests = **+0.0015**, CI includes 0 → **FAIL** (tie/slightly worse).
- Compounding slope: −0.09995, CI upper < 0 → **negative within-run trend**, but the frozen control also declines and the mean cost is not better.
- **Primary: FAIL.**

## Other results

- **Third-order:** NULL. Offline selection between FROZEN and CHAIN is below the best fixed arm.
- **Multilineage:** PASS. Exchange tests 1.63 vs best individual 3.20 in the analogous test; success non-inferior.
- **Held-out families 40–59:** NOT_ESTABLISHED. No inherited detectors; chain and no-inheritance both search.
- **Object-level capability:** FAIL. NO_INH 1.000 vs CHAIN 0.996; the task is at ceiling and the experiment does not show object-level compounding.
- **Meta-intelligence:** FAIL. The evolved selector does not improve over the frozen KSR-74 adaptive.

## What this establishes

The schedule-learning selector produces a negative within-run cost trend and preserves reliability, but the frozen KSR-74 adaptive selector is already at the same cost. The experiment therefore does **not** establish research-efficiency compounding against the strongest frozen control, and does **not** establish object-level or meta-level compounding.

## What it does not establish

- No exponential or unlimited growth claim.
- No cross-domain generalization claim.
- No external reproduction; 0.
- No AGI, established RSI, or Level E claim.

## Integrity

- Prereg SHA-256: `41702aae6bd781d6dccea064d43b41f15bfe714268f051bb23dcb741acf06396`
- KSR-74 Merkle: `b7ee9335ed4c5ab4277218cc54a5892c8538e92cbd63e2995a138ef73aa035d8`
- Verify: `python3 artifacts/ksr75/verify_offline.py`
