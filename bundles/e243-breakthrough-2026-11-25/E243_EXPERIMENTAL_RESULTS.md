# E243 — Complete Experimental Results & Track I Internal GI Proxy Matrix

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Throughput (G15):** 18 parallel jobs across 6 OS workers (203.332s worker CPU in 62.219s wall = **3.27× speedup**; $0.00 API spend; `neural_weight_modification = false`).

## Confirmatory Hypotheses (3 Fresh Salts, Holm-Bonferroni α = 0.05 across 25 Contrasts)
- **`H01_knowledge_breakthrough`:** **SUPPORTED** (`{"H01_hybrid_vs_replace": 0.001787028275, "H01_hybrid_vs_naive": 0.000416332856, "H01_hybrid_vs_2x": 0.005958557129}`)
- **`H02_knowledge_transfer_6domains`:** **SUPPORTED** (`{"H02_kn_vs_identity": 7.152557e-06, "H02_kn_vs_random": 0.005958557129, "H02_kn_vs_2x": 0.00244140625, "H02_kn_vs_strong_search": 0.000793457031}`)
- **`H03_procedure_transfer_unseen`:** **SUPPORTED** (`{"H03_proc_vs_e240": 0.0, "H03_proc_vs_random": 0.0, "H03_proc_vs_2x": 0.0}`)
- **`H04_noisy_discovery_beyond_ceiling`:** **SUPPORTED** (`{"H04_disc_vs_random": 1.3e-11, "H04_disc_vs_e240": 0.0, "H04_disc_vs_uncertainty": 0.024390175939}`)
- **`H05_causal_intervention_superiority`:** **NOT_SUPPORTED** (`{"H05_causal_vs_obs": 0.13059746474, "H05_causal_vs_random_int": 0.001416116796, "H05_causal_shift_repair": 0.002812178463}`)
- **`H06_recursive_research_improvement`:** **NOT_SUPPORTED** (`{"H06_rsi_vs_g0": 3.2596e-08, "H06_rsi_vs_e240": 1.0, "H06_rsi_vs_2x": 1.0, "H06_rsi_vs_greedy": 1.0, "H06_rsi_vs_random": 0.13059746474}`)
- **`H07_collective_ablation_and_byzantine`:** **SUPPORTED** (`{"H07_coll_vs_generalist": 0.0, "H07_coll_vs_ensemble": 0.0, "H07_coll_shared_vs_isolated": 0.0, "H07_coll_byzantine_resilience": 0.0}`)
- **`H08_persistence_8drills`:** **SUPPORTED** (`{}`)
- **`H09_adversarial_integrity_and_governance`:** **SUPPORTED** (`{}`)

## Track I — 15-Axis General Intelligence Capability Matrix (INTERNAL PROXY ONLY)
> INTERNAL PROXY EVALUATIONS ONLY — NOT official ARC-AGI, SWE-bench, OSWorld, or RSIGym benchmarks (external benchmarks BLOCKED). AGI: NOT ESTABLISHED.

| Capability Axis | Internal Proxy Score | Experimental Basis |
|---|---|---|
| `1_novel_problem_solving` | **0.7179** | Unseen bool_circuit + Sequence + Shifted POMDP sealed accuracy |
| `2_abstract_reasoning` | **0.6278** | Depth-6 2-tier hierarchical abstraction synthesis across 3 domains |
| `3_compositional_generalization` | **0.5208** | Depth-6 3-chunk non-identity compositional target tasks |
| `4_cross_domain_transfer` | **0.1458** | Accuracy gain of aligned transfer over identity transfer (6 domains) |
| `5_long_horizon_planning` | **0.7179** | Multi-step belief-guided POMDP & unseen domain transfer |
| `6_causal_reasoning` | **0.6002** | MAE reduction of Causal-Graph-Guided over Random Interventions on 12-node confounded SCMs |
| `7_learning_efficiency` | **-0.0864** | Accuracy gain of evolved procedure over 2x compute frozen E240 |
| `8_knowledge_retention` | **0.1111** | Retention gain of Hybrid Knowledge Organism over Replace-Oldest across 8 stages |
| `9_scientific_discovery` | **0.9111** | Exact law recovery across 256 noisy (12% flip), confounded, 15%-misspecified laws |
| `10_distribution_shift_adaptation` | **1.4534** | Post-shift MAE reduction via active causal model revision |
| `11_uncertainty_calibration` | **0.9929** | 1 - mean Brier score of falsifier collective + causal regime flagging |
| `12_error_correction` | **1.0** | Accuracy under Byzantine/misleading team member with Independent Falsifier |
| `13_governed_tool_use` | **1.0** | MCPGate default-deny + Ed25519 permit red-team conformance |
| `14_autonomous_research` | **0.4938** | 5-generation sealed accuracy of error-diagnosing recursive researcher |
| `15_long_horizon_consistency` | **1.0** | 8/8 real OS-process SIGKILL, lease contention, rollback & fence drills |
