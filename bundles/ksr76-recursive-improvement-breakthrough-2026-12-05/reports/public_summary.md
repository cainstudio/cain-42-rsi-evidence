# KSR-76 — failure-directed capability invention: primary PASS

**Status: AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

## Verdict

The ceiling-free world exposed a real capability gap, and failure-directed invention closed it. The primary object-level, efficiency, reliability, and held-out gates **PASS**.

| Arm | Success | Tests/task | Inventions |
|---|---:|---:|---:|
| **CHAIN** | **0.9917** | **1.1467** | **70** |
| Frozen KSR-74 | 0.7692 | 5.8375 | 0 |
| Reset | 1.0000 | 7.6842 | 0 |
| No inheritance | 1.0000 | 7.6842 | 0 |
| First order | 0.1846 | 5.0000 | 0 |
| Compute matched | 0.4483 | 4.0000 | 0 |
| Second-order no inherit | 0.9108 | 2.4948 | 684 |
| Ablated (no invention) | 0.4483 | 3.6308 | 0 |

### Primary

- **Object level, gens 10–20:** CHAIN − FROZEN = **+0.4121**, CI [0.3890, 0.4352] → **PASS**.
- **Efficiency:** CHAIN − RESET tests = **−6.5375**, CI [−6.9110, −6.1640] → **PASS**.
- **Reliability:** CHAIN − NO_INH success = **−0.00833**, CI [−0.01079, −0.00587], within margin 0.02 → **PASS**.
- **Held-out order 5:** CHAIN **0.9958** at 1.1417 tests vs FROZEN **0.0000** and RESET **0.0000** → **PASS**.
- **Primary: PASS.**

### Causal ablation

CHAIN − ABLATED = **+0.5433**, CI [0.5055, 0.5812]. Removing the invented detectors collapses the chain to the ablated level. The invented orders 1–4 are the causal mechanism.

### What did **not** improve

- **Meta-selector:** CHAIN_META − CHAIN success = **−0.00375**; tests difference CI includes 0 → **NULL**.
- **Third order:** threshold meta-selection → **NULL**.
- **Multilineage:** combined 0.9917 vs best individual 0.9917 → **NULL**.
- **External reproduction:** **0**.

## What this establishes

In a controlled world with hidden interaction orders, failure-directed invention plus inheritance produces **object-level capability gain** and **research-cost reduction** over frozen, reset, and ablated controls, and transfers to a **held-out order 5**. This is not a general intelligence claim, and it is not a meta-intelligence breakthrough: the meta-selector, third-order and multilineage tests are null.

## Integrity

- Prereg SHA-256: `ef842609d2038d568522c7ea6e552527fdd32f70c8e41cfd18f042af87311f42`
- KSR-75 baseline preserved.
- Verify: `python3 artifacts/ksr76/verify_offline.py`
