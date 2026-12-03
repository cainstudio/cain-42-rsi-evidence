# CAIN-42 Evolution 262 — Architecture & E258 Bottleneck Diagnosis

**Legal Entity:** FIRME AI CORPORATION  
**Canonical Identity:** CAIN-42 is an AGI–RSI research organism.  
**Mandatory Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL  
**Directive Executed:** `E259_INDEPENDENTLY_REPRODUCIBLE_RECURSIVE_INTELLIGENCE_ORGANISM` (executed in conflict-free namespace `E262`, lock commit `96724292c`)  
**Constraints:** `neural_weight_modification = false` · `$0.00` unauthorized API spend · OMEGA SEAL + MCPGate mandatory (`NO AUTHORIZATION → NO EXECUTION`).

---

## 1. Phase 2 Forensic Bottleneck Diagnosis of E258 (`223/264`, `OMEGA-000000211`)

Independent reproduction of `E258` (`artifacts/e262/E262_E258_FORENSIC_REPRODUCTION_REPORT.md`) confirmed every E258 number verbatim (`223/264`, `84.5%`) and exposed **five concrete architectural bottlenecks** that E262 directly targets:

| # | E258 Bottleneck | Forensic Evidence | Root Cause | E262 Architectural Upgrade |
|---|---|---|---|---|
| 1 | **`grid_ca` failure (`16/36`; `1/12` on `salt_main`)** | `inv_macros = 0/6` on all 3 salts in `cain/cain2027/e258/rsi_mitm_lab.py` | `_inv_grid_ca_op` matched wrong opcode names (`ca_rot_l`, `ca_rot_r`, `ca_inc_even`, `ca_rev`) while `e245` defines `CA_PRIM_NAMES = ('shl','shr','cm2','ievn','crev','swh','nad','ndf')`. Six of eight primitives (`shl`, `shr`, `cm2`, `ievn`, `crev`, `swh`) are exact bijections on $\mathbb{Z}_5^6$. | **`ResearchProgramAST7` Empirical Invertibility Probing + Exact Bijective Kernel + `inv_ratio`-Adaptive MITM Scheduling**: probes invertibility empirically against domain state transitions and dispatches symmetric (`4/4`), hybrid asymmetric (`6/2`), or forward macro-beam according to empirical `inv_ratio`. |
| 2 | **`bool_circuit` saturation ceiling (`17/36`)** | Only `4/6` concepts mined on `salt_main` & `salt_rep1` (`5/6` on `salt_rep2`) | `mine_macros_with_ast_v3` rejected `freq = 1` witnesses (`macro_gate_expr` threshold) and `tr_map` solved short tasks via 1-op aliases (`inv`) instead of capturing all unique 2-op composition concepts (`macro_cap = 6`). | **Expanded Witness Admission (`macro_cap = 8`, unique-2-op witness capture with `freq >= 1` fallback + suffix-aware inverse completion)** inside `ResearchProgramAST7`, evaluated symmetrically against frozen `CHAMPION_E258_AST` under equal compute. |
| 3 | **No persistent reusable Capability Lifecycle** | E258 mined disposable macros per salt without typed contracts, cross-domain transfer tracking, or shift-triggered retirement | Macros were raw `Tuple[str, ...]` pairs discarded after each salt; no persistent SQLite capability registry, no prerequisites/failure-condition schema, no retirement under distribution shift. | **12-Stage Open-World Capability Acquisition & Lifecycle Engine (`capability_lifecycle.py`)**: typed `CapabilityArtifact` with stable ID, version, formal description, prerequisites, validation suite, provenance, transfer history, confidence score, failure conditions, and retirement state, persisted to governed SQLite across clean OS restarts. |
| 4 | **Limited Causal World Model (Observational/Interventional only, 2-action update)** | E258 tested 96 12-node SCMs on post-shift interventional MAE only | Did not explicitly separate **Observation vs. Intervention vs. Counterfactual ($Y_x(u)$)**, did not test delayed intervention effects, feedback loops, or nonstationary mechanisms, and lacked a 5-action update policy (`update_immediately`, `gather_more_evidence`, `preserve_existing`, `maintain_competing_bma`, `abstain_insufficient_evidence`). | **General Causal World Model (`causal_general.py`)**: explicit Pearl 3-rung separation ($P(Y\mid X)$, $P(Y\mid do(X))$, $P(Y_x\mid X',Y')$), delayed-effect & feedback-loop & nonstationary shift worlds, 5-action adaptive policy, plus regression reproduction of E245's post-shift failure. |
| 5 | **Small-team Collective & Holm `p = 0` Display Bug** | E258 collective used 5 agents and `round(rm, 12)` displayed `p = 0` when `p < 5e-13` | `round(rm, 12)` violated scientific reporting rigor (`p = 0` is forbidden); collective lacked 12 distinct functional roles and full communication-cost / Byzantine / centralized equal-budget ablations. | **12-Role Heterogeneous Collective Scientific Intelligence (`collective_12roles.py`)**, **12-Stage Discovery Engine**, and **exact unrounded Holm-Bonferroni p-values** (scientific notation or `< 1e-300` bound; zero numerical `p = 0` enforced by offline verifier). |

---

## 2. E262 System Architecture (Six Integrated Subsystems)

All six subsystems operate inside the 15-subsystem hash-chained `OrganismEventBus` under `MCPTransparentInterceptor` + Ed25519 permits (`NO AUTHORIZATION → NO EXECUTION`, `neural_weight_modification = false`, `$0.00` unauthorized API spend):

### 2.1 Open-World Capability Acquisition & Lifecycle (`cain/cain2027/e262/capability_lifecycle.py`)
Implements the full 12-stage capability lifecycle across open-world symbolic & partially-observable state-machine environments (including brand-new unseen **Domain 10 `openworld_fsm`**: noisy observations, delayed effects, hidden mode bits, adversarial distractor actions, and mid-episode regime shifts):
1. Detect capability gap on failing task distribution.
2. Form competing mechanistic explanations (`H_invertible`, `H_shifted_mode`, `H_delayed_effect`, `H_noisy_channel`).
3. Select smallest informative experiment (maximum Expected Information Gain per probe).
4. Discover reusable programmatic solution.
5. Package solution as typed `CapabilityArtifact` (`capability_id`, `version`, `formal_description`, `prerequisites`, `validation_suite`, `provenance`, `transfer_history`, `confidence`, `failure_conditions`, `status`).
6. Validate independently via clean evaluator (separate from proposer).
7. Transfer to structurally different unseen domains/representations without retraining.
8. Record prerequisites and empirical failure boundaries.
9. Persist to governed SQLite database with SHA-256 integrity hash.
10. Reload from SQLite after a simulated/subprocess clean restart and compose in later tasks.
11. Detect applicability breakdown under post-shift regime change.
12. Retire (`RETIRED`) or revise (`SUPERSEDED -> v2`) when post-shift evidence invalidates the capability.

### 2.2 `ResearchProgramAST7` & 12-Arm Equal-Compute RSI (`ast_v7.py`, `champions.py`, `rsi_v7_lab.py`)
- **Immutable Predecessor Registry:** Freezes `CHAMPION_E258_AST` (exact winning AST from E258 `OMEGA-000000211`), `CHAMPION_E248_AST`, `CHAMPION_E245_RECURSIVE`, and `CHAMPION_E243` as read-only baselines.
- **7th-Generation AST Program (`ResearchProgramAST7`):** Extends `ResearchProgramAST6` with empirical invertibility ratio (`inv_ratio`) routing inside `mitm_expr`, `witness_gate_expr` for high-recall macro admission, and `10/10` AST sandbox defenses (blocking `eval`, `exec`, `import`, attribute escape, recursion bomb, oversize AST, unbounded constants, NaN/Inf, disallowed ops, and unauthorized self-promotion).
- **12 Arms × 7 Sealed Domains × 3 Fresh Salts:** Equal per-task evaluation budget (`480` evals; `960` for `compute_matched_frozen_champion` 2× control) across `algebra`, `graph_rules`, `pomdp_plan`, `bool_circuit`, `grid_ca`, `stack_vm`, `perm_cipher`, plus open-world Domain 10 `openworld_fsm`.

### 2.3 General Causal World Model (`cain/cain2027/e262/causal_general.py`)
- Explicit 3-rung causal engine:
  - **Rung 1 (Observation):** $E[Y \mid X = x]$ via observational correlation (confounded by $U$).
  - **Rung 2 (Intervention):** $E[Y \mid do(X = x)]$ via structural back-door / mutilated graph adjustment.
  - **Rung 3 (Counterfactual):** $E[Y_x \mid X_{\text{obs}}, Y_{\text{obs}}]$ via Abduction ($\hat{U}$ posterior) → Action (mutilate $X \leftarrow x$) → Prediction.
- **Challenging Dynamics:** Delayed intervention effects (lag $k=2$), feedback loops (bounded damped recurrence), nonstationary structural drift, plus 96 sparse-shift 12-node 3-confounder SCMs across 4 shift regimes (`abrupt`, `null`, `gradual`, `multi_severe`).
- **5-Action Adaptive Update Policy:** `update_immediately`, `gather_more_evidence`, `preserve_existing`, `maintain_competing_bma`, `abstain_insufficient_evidence`.
- **Regression Verification:** Explicitly reproduces E245's naive post-shift failure and proves E262 avoids it without sacrificing null-shift stability.

### 2.4 12-Stage Scientific Discovery & 12-Role Heterogeneous Collective (`collective_12roles.py`)
- **12-Stage Discovery:** Observation → anomaly detection → competing hypotheses → EIG/CMI/cost-aware VoI experiment selection → governed execution → independent falsification → confidence calibration → negative-result preservation → novelty verification against prior library → governed archival.
- **12 Distinct Functional Roles:**
  1. `ResearchDirector` · 2. `HypothesisGenerator` · 3. `MathematicalAnalyst` · 4. `ProgramSynthesizer` · 5. `CausalScientist` · 6. `ExperimentalDesigner` · 7. `DomainSpecialist` · 8. `AdversarialCritic` · 9. `IndependentFalsifier` · 10. `StatisticalAuditor` · 11. `EvidenceCurator` · 12. `GovernanceMonitor`.
- **6 Equal-Budget Ablations:** Best individual specialist, independent parallel workers, knowledge-sharing ablation, communication-cost ablation, Byzantine deceptive-worker stress test, and equal-budget centralized control.

### 2.5 Append-Only Hash-Chained Checkpointing & 14 Continuity Drills (`persistence_v3.py`)
Exercises all 8 directive-mandated fault/recovery classes plus E258 continuity drills:
1. Process termination (`SIGKILL`/restart recovery) · 2. Worker failure & reassignment · 3. Partial torn JSON write · 4. Interrupted tool call · 5. Interrupted publication state · 6. Corrupted checkpoint hash mismatch · 7. Invalid/expired authorization rejection (`OMEGA-000000211` expired check + forged token) · 8. Budget exhaustion graceful halt — plus 6 hash-chain/replay/idempotency drills (`14/14`).

### 2.6 Zero-CAIN-Import Clean-Copy Offline Verifier (`verify_e262_offline.py`)
Imports only Python stdlib + `cryptography.hazmat` (zero CAIN package imports). Independently verifies:
- SHA-256 + RFC 6962 Merkle root + Ed25519 manifest signature
- 5-salt isolation commitments (`dev_salt`, `cal_salt`, `salt_main`, `salt_rep1`, `salt_rep2`)
- Raw witness re-execution across all symbolic domains (using exact verified opcodes!)
- Independent statistical recalculation (exact binomial/sign, Wilcoxon/bootstrap, Holm-Bonferroni)
- Zero numerical `p = 0` compliance check
- `G01–G26` acceptance registry & E258 provenance reconciliation integrity.
