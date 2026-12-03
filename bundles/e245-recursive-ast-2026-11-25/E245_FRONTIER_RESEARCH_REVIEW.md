# E245 — Frontier Research Review & Experimental Design Extraction

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Entity:** FIRME AI CORPORATION  
**Rule:** Published author claims are never treated as CAIN evidence. Only methods directly implemented and tested under E245 controls count as CAIN empirical findings.

| Work | Research Question & Mechanism | Baselines & Compute | Known Limitations | E245 Experimental Test Extracted |
|---|---|---|---|---|
| **Darwin Gödel Machine (arXiv:2505.22954)** | Open-ended archive of self-modifying coding agents validated empirically | Greedy & no-RSI baselines; high frontier LLM cost | Archive parent-selection itself is fixed; potential benchmark overfitting | **Track A/B/C:** Initialize from **Strongest Verified Champion** (not weak G0) and evolve **executable symbolic ASTs** (`ResearchProgramAST`) vs Greedy, Random, Evolutionary, Beam, and 2× Compute. |
| **AIDE² (arXiv:2609.26457)** | Dual-loop autoresearch rewriting inner search harness | AIDE baseline; 3 seeds × 50 steps | High seed variance; authors caution against universal superiority claims | **Track B/C:** Multi-generation AST evolution over search priority, macro gating, adaptive budget allocation, and knowledge policy across 3 fresh salts. |
| **MetaSkill-Evolve (arXiv:2607.05297)** | Two-timescale task-skill + meta-skill evolution | Static/no-skill baselines | Weak compute-matched baselines | **Track D:** Explicit `MetaResearchKnowledgeBase` recording strategy operating conditions & failure boundaries; test meta-policy transfer onto unseen regime combinations. |
| **DiscoveryRSI (arXiv:2610.23839)** | Hypothesis trees + credit assignment + replay | Base LLM | Secondary comparative claims | **Track F:** Incomplete hypothesis space requiring **symbolic synthesis of novel composite rules** under 10% adversarial flips + nonstationary drift + Independent Falsifier. |
| **RSIGym & RSI-Env (arXiv:2610.10310; 2611.01736)** | Persistent EaaS research environments with budget controls | GPU + ~$500/benchmark | Requires paid compute/GPU; forgetting across rounds | **Track I & K:** 10-drill long-horizon campaign continuity + honest **BLOCKED** External Benchmark Readiness Matrix (ARC-AGI, SWE-bench, OSWorld, RSIGym). |
| **SwarmRSI (arXiv:2610.20431)** | Cross-agent evolutionary recombination | Single-agent baselines | Correlated failure under shared memory; compute matching | **Track H:** Test collective against **Best Individual Specialist** (not just weak generalist!) + shared-memory correlated-failure & Byzantine resilience check. |
| **Genetic Programming / Typed AST Synthesis (Koza; DreamCoder; Stitch)** | Typed symbolic AST evolution with parsimony pressure & counterexample-guided refinement (CEGIS) | Fixed parameter optimization | AST bloat without parsimony; slow evaluation | **Track B:** Strict typed sandbox (`max_nodes=24`, `max_depth=5`), parsimony tie-breaking, 8 mutation operators including counterexample-guided AST synthesis, compared directly vs fixed scalar parameter optimization! |
