# CAIN-42 E196 — Negative Results, Non-Promotions & Honest Limitations

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · EXTERNAL REVIEW: NOT COMPLETED**

- **main non-promoted generations:** `['G4']`.
- **main NOT supported:** `H1_multigen_compounding`.
- **main NOT supported:** `H2_beats_5x_and_fixes_e180`.
- **main NOT supported:** `H3_maturation_beats_e195_and_random`.
- **main NOT supported:** `H4_lodo_zeroshot_realdata`.
- **main step `G0->G1` (estimation_gp):** `promoted=True`, `Δ=+0.01365`, `p=0.3609`.
- **main step `G1->G2` (exploration_acq):** `promoted=True`, `Δ=+0.01669`, `p=0.3511`.
- **main step `G2->G3` (online_lml_noise_adapt):** `promoted=True`, `Δ=-0.00495`, `p=0.55`.
- **main step `G3->G4` (joint_meta_transfer):** `promoted=False`, `Δ=+0.00000`, `p=1`.
- **rep non-promoted generations:** `['G4']`.
- **rep NOT supported:** `H1_multigen_compounding`.
- **rep NOT supported:** `H2_beats_5x_and_fixes_e180`.
- **rep NOT supported:** `H3_maturation_beats_e195_and_random`.
- **rep step `G1->G2` (exploration_acq):** `promoted=True`, `Δ=-0.01183`, `p=0.6304`.
- **rep step `G2->G3` (online_lml_noise_adapt):** `promoted=True`, `Δ=-0.00738`, `p=0.5706`.
- **rep step `G3->G4` (joint_meta_transfer):** `promoted=False`, `Δ=+0.00000`, `p=1`.

## Methodological Limits
- Disclosed 4-stage modular curriculum (`estimation_gp -> exploration_acq -> online_lml_noise_adapt -> joint_meta_transfer`) inside a bounded 16D space; same organization built domains, solver, and verifier; no external review.
- Single host, deterministic synthetic + bundled scikit-learn datasets (`breast_cancer`, `wine`, `digits`), $0 API spend, no LLM weights changed.
- Engine source code stays private under the CAIN-42 IP rule (SHA-256 committed in frozen preregistration).
