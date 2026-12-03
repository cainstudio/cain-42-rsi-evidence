# CAIN-42 E195 — Negative Results, Non-Promotions & Honest Limitations

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · EXTERNAL REVIEW: NOT COMPLETED**

## What Did NOT Pass or Plateaued
- **main salt non-promoted generations:** `['G1', 'G3', 'G4']` (held-out dev-val gate rejected candidates that did not exceed `accept_margin=0.004`).
- **main salt hypothesis NOT supported:** `H1_multidomain_rsi_gain`.
- **main salt vs strong hand-crafted E160 isotropic UCB (`G0_E160`):** `Δ=+0.27632` (`p=9.851e-07`). Beat hand-crafted baseline.
- **main step `G0->G1`:** `promoted=False`, `Δ=+0.00000`, `p=1` (individual step not significant or plateaued).
- **main step `G2->G3`:** `promoted=False`, `Δ=+0.00000`, `p=1` (individual step not significant or plateaued).
- **main step `G3->G4`:** `promoted=False`, `Δ=+0.00000`, `p=1` (individual step not significant or plateaued).
- **rep salt non-promoted generations:** `['G1', 'G4']` (held-out dev-val gate rejected candidates that did not exceed `accept_margin=0.004`).
- **rep salt vs strong hand-crafted E160 isotropic UCB (`G0_E160`):** `Δ=+0.19286` (`p=2.777e-05`). Beat hand-crafted baseline.
- **rep step `G0->G1`:** `promoted=False`, `Δ=+0.00000`, `p=1` (individual step not significant or plateaued).
- **rep step `G2->G3`:** `promoted=True`, `Δ=+0.01004`, `p=0.3221` (individual step not significant or plateaued).
- **rep step `G3->G4`:** `promoted=False`, `Δ=+0.00000`, `p=1` (individual step not significant or plateaued).

## Structural & Methodological Limits
- Same organization (FIRME AI CORPORATION) built the domains, engine, and offline verifier; no independent external review.
- Single host, deterministic synthetic + bundled scikit-learn (`breast_cancer`, `wine`, `digits`) domains; $0 API spend; no foundation-model weights updated.
- Search operates inside a finite 14D researcher-configuration space; gains plateau once near-optimal GP/acquisition settings are discovered on dev tasks.
- Engine source code is withheld from the public bundle under the CAIN-42 IP rule (preregistration commits to engine SHA-256).
