# E248 — Frontier Research Review: Self-Improving Program Evolution & Robust Causal Adaptation

**Entity:** FIRME AI CORPORATION · **Status:** **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## 1. Primary 2024–2026 Research Surveyed
1. **Darwin Gödel Machine (DGM)** — Zhang, Hu, Lu, Lange, & Clune (UBC / Vector / Sakana AI, *arXiv:2505.22954*): Replaces proof-gated self-modification with an **open-ended stepping-stone archive** of empirically validated self-modifying agents. Key lesson for CAIN E248: **never collapse evolution to a single greedy lineage** — maintaining an archive of diverse stepping-stone specialists prevents local-optimum stagnation (which halted E245 after Gen 1) and enables cross-domain recombination.
2. **AlphaEvolve** — Novikov et al. (Google DeepMind, *arXiv:2506.13131*): Evolutionary algorithmic discovery coupling structural code edits with automated scoring evaluators (e.g., 48-multiplication `4×4` complex matrix algorithm). Key lesson for CAIN E248: **evolve algorithmic structure (search scheduling, branching control, priority queues, macro gating), not just scalar weights** inside a rigid loop.
3. **Self-Improving Coding Agent & CodeEvolve** — Robeyns, Szummer, & Aitchison (*arXiv:2504.15228*) and *arXiv:2510.14150*: Island-based evolutionary search, meta-prompting, and self-reflection improving agent scaffolds without modifying neural weights (`neural_weight_modification = false`).
4. **Sparse Mechanism Shift Hypothesis & Bayesian Causal Discovery / BMA** — Schölkopf et al. and 2024–2026 ICML/arXiv preprints (*Sparse Causal Discovery with Generative Intervention*, *Continuous Bayesian Model Selection*, *Large-Scale Bayesian Causal Discovery*): Distribution shifts typically alter only a **sparse subset of causal mechanisms**. Replacing an entire SCM after shift destroys invariant mechanisms and amplifies finite-sample variance. Robust adaptation requires **change-point detection + Bayesian Model Averaging (BMA) + regularized conservative posterior updating** that retains frozen invariant mechanisms when post-shift evidence is sparse or absent.

## 2. Honest Capability Comparison vs Frontier Laboratories
| Capability Dimension | Frontier Literature Status | CAIN-42 E248 Status | Gap / Blocker |
|---|---|---|---|
| Archive-backed executable program evolution | Open-ended Python codebases (DGM, AlphaEvolve) on SWE-bench / math kernels | Typed, sandboxed 5-module `ResearchProgramAST` (max 24 nodes/module, pure interpreter) on 8 internal symbolic/causal domains | No LLM code-generation calls (`$0.00` spend); internal substrate only |
| Sparse-mechanism BMA causal shift adaptation | Nonparametric/neural DAG posteriors & graph domain adaptation | Exact Bayesian Model Averaging + symmetric contrastive `do(±v)` interventions + change-point gating on 12-node 3-confounder SCMs | Linear-Gaussian + confounded SCM family only |
| Cryptographic governance & offline verification | Rarely enforced in research scaffolds | Mandatory MCPGate default-deny, Ed25519 single-use permits, OMEGA SEAL, zero-CAIN-import verifier | External third-party human audit `BLOCKED` |
| External standard benchmarks (`ARC-AGI`, `SWE-bench`, `OSWorld`, `RSIGym`) | Public leaderboards with frontier LLMs & GPU compute | Adapter contracts documented; official execution **`BLOCKED`** | `$0.00` unauthorized API spend / no external credentials |

CAIN-42 does **not** claim to surpass frontier laboratories without comparable external benchmark evaluation.
