# E243 — Generalization & 6-Domain Cross-Domain Transfer Report (Track B, Gates G06 & G07)

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

Covers all 10 required scenarios across 6 domains (including genuinely unseen Domain 6: 6-bit Boolean Circuit Logic `bool_circuit`), with `leakage_overlap = 0`.
Bytes transferred (salt_main): `{"knowledge_bytes": 275, "procedure_bytes": 275, "procedure_domain_content_bytes": 0}`.

## G06 — Frozen Non-Identity Knowledge Transfer (`SUPPORTED`)
- vs Identity: 75/144 vs 54/144 (+21/-0, Δ=+0.146, 95% CI [+0.090, +0.208], p=4.77e-07) · Holm p = `7.152557e-06`
- vs Random Mapping: 75/144 vs 60/144 (+18/-3, Δ=+0.104, 95% CI [+0.049, +0.160], p=7.45e-04) · Holm p = `0.005958557129`
- vs 2× Compute Scratch: 75/144 vs 63/144 (+12/-0, Δ=+0.083, 95% CI [+0.042, +0.132], p=2.44e-04) · Holm p = `0.00244140625`
- vs Strong Search Matched: 75/144 vs 61/144 (+14/-0, Δ=+0.097, 95% CI [+0.049, +0.146], p=6.10e-05) · Holm p = `0.000793457031`
- vs E240 Baseline: 75/144 vs 60/144 (+15/-0, Δ=+0.104, 95% CI [+0.056, +0.153], p=3.05e-05)

## G07 — Frozen Learning-Procedure Transfer (`SUPPORTED`, 0 Domain Bytes Transferred)
Evaluated on Sequence DSL + **Unseen Boolean Circuit Logic** + Shifted POMDP:
- vs Frozen E240: 112/156 vs 50/156 (+63/-1, Δ=+0.397, 95% CI [+0.321, +0.481], p=3.52e-18) · Holm p = `0.0`
- vs Random Procedure: 112/156 vs 50/156 (+64/-2, Δ=+0.397, 95% CI [+0.321, +0.481], p=3.00e-17) · Holm p = `0.0`
- vs 2× Compute E240: 112/156 vs 50/156 (+63/-1, Δ=+0.397, 95% CI [+0.321, +0.481], p=3.52e-18) · Holm p = `0.0`

## Scenario 10 — Misleading / Negative Transfer Trap
- `salt_main`: guard_retired=`True`, guarded=`1/14` vs blind=`1/14`
- `salt_rep1`: guard_retired=`True`, guarded=`1/14` vs blind=`1/14`
- `salt_rep2`: guard_retired=`False`, guarded=`0/14` vs blind=`0/14`
