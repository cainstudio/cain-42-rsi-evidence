# E248 — Cryptographically Frozen Preregistration (Directive E246, Gate G05)

**Entity:** FIRME AI CORPORATION · **Status:** **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**  
**Preregistration SHA-256:** `10a8717ed68d1f3aae24e00e66f210c9292448299a1ea33a605d018fb25dcf5a`  
**Master 5-Salt Commitment SHA-256:** `c59fc0fea816c5da5714cf159e5a0ebab003401b82988690b3973cc91b15797b`  
**Parent Commit:** `88b93141d450311e5e0a66f2e7d451cf3cf6e607` · **Sealed Tasks Generated Before Freeze:** `false`

## 1. Five-Salt Strict Isolation Protocol
- `dev_salt` (`c6c79d446cee1b5b…`): AST mutation credit assignment ONLY (`algebra`, `graph_rules`, `pomdp_plan`).
- `cal_salt` (`db116ac0e22e36b6…`): Champion selection & non-regression promotion gate ONLY (`algebra`, `graph_rules`, `pomdp_plan`).
- `salt_main` (`d1917b759337aa39…`), `salt_rep1` (`46ef53a232c26594…`), `salt_rep2` (`a9a0ef1d1914c7e5…`): Untouched sealed confirmation across 6 domains including **3 completely unseen domains** (`bool_circuit`, `grid_ca`, `stack_vm`).

## 2. Preregistered Confirmatory Hypotheses (Global Holm-Bonferroni α = 0.05 across 24 Contrasts)
- **`H01_robust_recursive_ast_rsi`:** e248_ca_dgm_recursive_ast beats strongest frozen predecessor (max(E243, E245)) AND all compute-matched controls (2x frozen, greedy, random AST, evolutionary AST, beam AST, hand-designed, non-recursive knowledge) with Holm p < 0.05 and delta >= +0.05, positive on all 3 fresh salts, positive on unseen domains (bool_circuit, grid_ca, stack_vm), and max per-domain regression >= -0.05.
- **`H02_robust_causal_bma_adaptation`:** bma_sparse_shift_adapter beats observation_only, random_cost_matched, frozen_stale_model, and e245_naive_active_revision (Holm p < 0.05) across 96 12-node 3-confounder SCMs (4 shift regimes, strict cost_budget=7.5), incurs no null-shift overfitting (null MAE <= frozen + 0.15), beats frozen on all 3 salts, and achieves calibrated uncertainty on all 3 salts.
- **`H03_compositional_generalization_8dom`:** Beats E243, 2x compute, and identity transfer (Holm p < 0.05) across 180 tasks including brand-new unseen Domain 8 (stack_vm) and hybrid tasks with leakage_overlap == 0.
- **`H04_discovery_4stage_ooc_synthesis`:** Beats Fixed-Catalog EIG and Uncertainty Sampling (Holm p < 0.05) across 96 adversarial discovery tasks with 4-stage epistemic classification.
- **`H05_collective_specialist_falsifier`:** Strict equal-budget (24 probes/task) Collective+Falsifier beats Best Individual Specialist, Isolated Memory, and Byzantine Majority Vote (Holm p < 0.05) + 100% collective AST review pass.
- **`H06_multigenerational_retention`:** All 3 independently seeded lineages produce >= 1 positive sealed improvement step and retain net gain over strongest frozen predecessor on all 3 fresh salts.
- **`H07_continuity_12drills`:** 12/12 OS/SQLite/AST-lineage/causal-revision/publication-non-promotion continuity drills pass.
- **`H08_integrity_governance_sandbox`:** 19/19 scientific-integrity attacks caught + 16/16 MCPGate red-team vectors pass + 9/9 AST security sandbox attacks rejected + live hosted cainstudio.online/mcp HTTP [200, 200].
