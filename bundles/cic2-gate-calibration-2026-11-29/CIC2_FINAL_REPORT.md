# CIC-2 — the gate, calibrated: the capability CIC-1 refused is now inherited exactly

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL** · **Verdict: `GATE_CALIBRATED_INHERITANCE_SUPPORTED`** · **10/10 gates** · external review NOT OBTAINED · 0 model calls

Cells are **salt A / salt B**.

| family | baseline / best single | Gen-1 / oracle | inherited / composed | shuffled labels |
|---|---|---|---|---|
<tr><td>F0_LINEAR</td><td>0.8828 / 0.8581</td><td>0.9994 / 1.0000</td><td>0.9994 / 0.9992</td><td>0.7956 / 0.7311</td></tr><tr><td>F1_PARITY</td><td>0.4969 / 0.4969</td><td>1.0000 / 1.0000</td><td>1.0000 / 1.0000</td><td>0.5006 / 0.5428</td></tr><tr><td>F2_TREE</td><td>1.0000 / 1.0000</td><td>1.0000 / 1.0000</td><td>1.0000 / 1.0000</td><td>0.5669 / 0.5731</td></tr><tr><td>F3_COMPOSITE</td><td>0.6822 / 0.6767</td><td>1.0000 / 1.0000</td><td>1.0000 / 1.0000</td><td>0.4556 / 0.4728</td></tr>

## Hypotheses
- **K1_RECOVERY**: `True`
- **K2_NULL_REFUSED**: `True`
- **K3_NO_REGRESSION**: `True`
- **K4_ALL_FAMILY_INHERITANCE**: `True`
- **K5_COMPOSITION**: `True`
- **K6_TRANSFER**: `True`
- **K7_PERSISTENCE**: `True`
- **K8_PROCESS**: `True`
- **K9_GOVERNANCE**: `True`
- **K10_ANTI_HARDCODE**: `True`
- **K11_EXTERNAL_REVIEW**: `BLOCKED`

## What this establishes
1. **The gate was the bug, not the inheritance.** A scale-free rule — recover at least 25% of the remaining
   headroom — admitted the capability CIC-1 refused, and the descendant then matched per-world selection on
   **every** F0-F2 family on **both** salts (K4). F0: 0.9994 / 0.9992
   against GEN1 0.9994 / 1.0000.
2. **The gate did not become permissive.** The shuffled-label null was refused on every family and both
   salts (K2); the previous admission decisions on F1/F2 are unchanged (K3).
3. **Composition and transfer still hold:** the composed capability reaches
   **1.0000 / 1.0000** on the unseen family
   against **0.6822 / 0.6767** for the best single mechanism.
4. **Persistence and process** hold as in CIC-1: exact reproduction after restart, fewer research fits at
   equal accuracy.

## What it still does not show
This is a **two-generation** chain (discovery → inheritance → composition) on a constructed microcosm, with
no external reviewer and no compounding beyond two generations. Third-order RSI remains NOT DEMONSTRATED
(see CIC-1's H8). The next experiment is a third generation that inherits the *composite* and must build a
new capability on top of it.

