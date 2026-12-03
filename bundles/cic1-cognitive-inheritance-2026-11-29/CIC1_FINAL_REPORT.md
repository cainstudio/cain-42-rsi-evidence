# CIC-1 — a descendant that inherits, composes and keeps a capability, and a gate that refused one

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL** · **Verdict: `NOT_SUPPORTED`** · **8/9 gates** · external review NOT OBTAINED · 0 model calls

Cells are **salt A / salt B**.

| family | arms (see header) |
|---|---|
<tr><td>F0_LINEAR</td><td>0.9222 / 0.9078</td><td>1.0000 / 1.0000</td><td>1.0000 / 0.9078</td><td>0.7869 / 0.7581</td></tr><tr><td>F1_PARITY</td><td>0.4994 / 0.5078</td><td>1.0000 / 1.0000</td><td>1.0000 / 1.0000</td><td>0.5044 / 0.5900</td></tr><tr><td>F2_TREE</td><td>1.0000 / 1.0000</td><td>1.0000 / 1.0000</td><td>1.0000 / 1.0000</td><td>0.5533 / 0.5931</td></tr><tr><td>F3_COMPOSITE</td><td>0.6517 / 0.6525</td><td>1.0000 / 1.0000</td><td>1.0000 / 1.0000</td><td>0.4631 / 0.4775</td></tr>

*F0–F2 columns: BASE (always TREE2), GEN1 (per-world exhaustive selection), REGISTRY (descendant, fresh
process), REGISTRY on shuffled labels. F3 columns: best single mechanism, REGISTRY composite, the true
residual composite, shuffled-label control.*

## Hypotheses
- **H1_ACQUISITION**: `True`
- **H2_INHERITANCE**: `False`
- **H3_REGISTRY_INTEGRITY**: `True`
- **H4_COMPOSITION**: `True`
- **H5_TRANSFER**: `True`
- **H6_PERSISTENCE**: `True`
- **H7_PROCESS**: `True`
- **H9_GOVERNANCE**: `True`
- **H10_ANTI_HARDCODE**: `True`
- **H8_EXTERNAL_REVIEW**: `BLOCKED`
- **H8_META_NONINFERIOR**: `True`

## What the run establishes
1. **Acquisition (H1).** Per-world selection beats the fixed default by a wide margin on both salts.
2. **Composition (H4) and transfer (H5).** A capability composed only from *admitted* parts reaches
   **1.0000 / 1.0000** on a family where the
   best single mechanism reaches **0.6517 / 0.6525** —
   about +0.35 on both salts, within 0.05 of the true residual composite.
3. **Persistence (H6).** A second process re-opened the signed store, re-verified the chain and reproduced
   every sealed accuracy exactly (max difference 0).
4. **Research process (H7).** The probe-ordered policy reached the same accuracy with strictly fewer
   mechanism fits than the exhaustive process on both salts.
5. **Governance (H9) and anti-hardcoding (H10).** Replay, expiry, revocation and a forged signature were
   refused; a fresh permit was accepted; shuffled-label fits stayed at the majority floor.

## What failed, and why it is the interesting result
**H2 did not hold on salt B.** The development gate admitted `LINEAR` on salt A and **refused** it on salt B:
its dev advantage over TREE2 was 0.0417 against a preregistered 0.05 bar. The descendant did exactly what a
fail-closed system should — it used the default for that family instead of inventing a capability — and
scored 0.9078 against GEN1's 1.0000. Inheritance is
therefore demonstrated **conditionally** (every admitted family is reproduced exactly; exploratory), not by
the preregistered all-family rule. The verdict stays `NOT_SUPPORTED`.

**H8 (meta) is not demonstrated.** A meta-policy choosing between the probe-ordered and fixed processes was
non-inferior but never strictly better; third-order improvement is reported as `NOT_DEMONSTRATED`.

## The next experiment
Calibrate the admission gate: replace the point-estimate bar with a lower confidence bound on the dev
advantage (and report the sealed outcome of the refused family as the cost of the gate). Preregister on fresh
salts; do not relax the 0.05 effect size, only how it is estimated.

