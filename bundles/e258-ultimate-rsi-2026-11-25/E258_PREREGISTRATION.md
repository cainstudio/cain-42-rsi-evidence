# E258 — Cryptographically Frozen Preregistration (Gate G05)

**Entity:** FIRME AI CORPORATION · **Status:** **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**  
**Preregistration SHA-256:** `3eaa522ec28ff0c6fff0944b4390f664aae2b6a1ffd709e9a61bd747cf80349c` · **Master 5-Salt Commitment:** `f12f6905cea363583425a687d84ff6fd7100608ad68a2b0933eda1953d1fdd2b`  
**Parent Commit:** `0409f39da3679f306867da041514335fb896189c` · **Sealed Tasks Generated Before Freeze:** `false`

## Preregistered Hypotheses (25 Global Holm-Bonferroni Contrasts, α = 0.05)
- **`H01_island_mitm_recursive_ast_rsi`:** e258_island_mitm_recursive_ast beats strongest frozen predecessor (max(E243, E245, E248)) AND ALL 11 other arms (including frozen E248, 2x compute, greedy, random AST, evolutionary AST, beam AST, hand-designed, non-recursive knowledge, no-knowledge) with Holm p < 0.05 AND delta >= +0.05, positive on all 3 fresh salts, positive on 4 unseen domains (bool_circuit, grid_ca, stack_vm, perm_cipher), and max per-domain regression >= -0.05.
- **`H02_robust_causal_bma_adaptation`:** bma_sparse_shift_adapter beats Obs, Random, Frozen, and E245 Naive (Holm p < 0.05) across 96 3-confounder SCMs (4 shift regimes, strict cost_budget=7.5), no null-shift overfitting (<= frozen + 0.15), beats frozen on all 3 salts, calibrated on all 3 salts.
- **`H03_compositional_generalization_9dom`:** Beats E248, 2x compute, and identity transfer (Holm p < 0.05) across 180 tasks including brand-new unseen Domain 9 (perm_cipher) with leakage_overlap == 0.
- **`H04_discovery_4stage_ooc_synthesis`:** Beats Fixed-Catalog EIG and Uncertainty Sampling (Holm p < 0.05) across 96 adversarial discovery tasks.
- **`H05_collective_specialist_falsifier`:** Strict equal-budget (24 probes/task) Collective+Falsifier beats Best Specialist, Isolated Memory, and Byzantine Majority (Holm p < 0.05) + 100% collective AST review.
- **`H06_multigenerational_retention`:** All 3 independently seeded lineages produce >= 1 positive sealed improvement step and retain net gain over strongest frozen predecessor on all 3 fresh salts.
- **`H07_continuity_12drills`:** 12/12 OS/SQLite/AST-lineage/causal-revision/publication continuity drills pass.
- **`H08_integrity_governance_sandbox`:** 19/19 integrity + 16/16 MCPGate red-team + 10/10 AST sandbox + live hosted cainstudio.online/mcp HTTP [200, 200].
