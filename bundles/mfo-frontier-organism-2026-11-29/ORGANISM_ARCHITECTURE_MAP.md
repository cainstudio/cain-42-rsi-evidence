# CAIN-42 Maximum Frontier Organism — Architecture Map

**Entity:** FIRME AI CORPORATION  
**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL

## 1. Alignment with the Canonical CAIN 7-Moat Trust Control System

The Maximum Frontier Organism extends — and NEVER renames, reorders, replaces, or bypasses — the canonical **7-Moat Trust Control System** (`docs/architecture/CAIN-7-MOATS.md`). Intelligence engines propose; the 7-Moat Trust Fabric, **OMEGA SEAL**, and **MCPGate** decide and enforce.

```
┌────────────────────────────────────────────────────────────────────────────┐
│                   CANONICAL CAIN 7-MOAT GOVERNANCE LAYER                   │
│  M1 Trust State · M2 Security Context · M3 Trust Graph · M4 Provenance     │
│  M5 Predictive Blast Radius · M6 Adversarial · M7 Autonomous Control Loop  │
│          OMEGA SEAL (Ed25519, single-use) + MCPGate (default-deny)         │
└───────────────────────────────────▲────────────────────────────────────────┘
                                    │ Every consequential action requires
                                    │ OMEGA SEAL redemption before execution
┌───────────────────────────────────┴────────────────────────────────────────┐
│            UNIFIED 15-STAGE COGNITIVE LOOP (unified_loop.py)               │
│  OBSERVE → WORLD MODEL → UNCERTAINTY → GOAL → HYPOTHESES → EXPERIMENT      │
│  → AUTHORIZE (OMEGA+MCPGate) → EXECUTE → VERIFY → UPDATE MODEL             │
│  → ACQUIRE CAPABILITY → TEST TRANSFER → IMPROVE PROCESS → PRESERVE → LOOP  │
├───────────────┬───────────────────┬──────────────────┬─────────────────────┤
│ ENGINE 1      │ ENGINE 2          │ ENGINE 3         │ ENGINE 4            │
│ World-Model & │ Open-World        │ Continual        │ Recursive           │
│ Causal Engine │ Discovery &       │ Learning &       │ Self-Improvement &  │
│ (Bayesian SCM │ Curiosity Engine  │ Capability Acq.  │ MAP-Elites QD       │
│  + do-calc +  │ (10-field Q-gen + │ (10-field Skill  │ (Levels 1-4,        │
│  counterfact) │  VOI stopping)    │  Induction/Rollb)│  10-arm Gen0-G3)    │
├───────────────┴───────────────────┼──────────────────┴─────────────────────┤
│ ENGINE 5                          │ ENGINE 7                               │
│ Collective Intelligence           │ Persistent Organism & Evolutionary     │
│ (7 distinct specialist roles,     │ Memory (5 SQLite WAL Ed25519-signed    │
│  Byzantine-resistant synthesis,   │  stores, contradiction & decay mgmt,   │
│  disagreement-driven probing)     │  grants_authority=False always)        │
└───────────────────────────────────┴────────────────────────────────────────┘
                                    │
                                    ▼  (Strict architectural separation)
┌────────────────────────────────────────────────────────────────────────────┐
│        ENGINE 6: INDEPENDENT TRUTH & SCIENTIFIC EVALUATION ENGINE          │
│  engine6_truth_evaluator.py  +  Zero-Import Standalone OFFLINE_VERIFIER.py │
│  Sealed salt commitments · Paired bootstrap CIs · Holm-Bonferroni ·        │
│  FAR/FRR injection probes · Contamination & shortcut detectors             │
└────────────────────────────────────────────────────────────────────────────┘
```

## 2. Module & Interface Map (`cain/maximum_frontier_organism/`)

| Component | File | Responsibilities | Primary State | Failure Modes & Guards |
|---|---|---|---|---|
| **Baseline & Public Audit** | `baseline_audit.py` | Reconstruct git/claims/seals baseline; audit public endpoints | Read-only repo + HTTP | Detects seal index drift & unreachable DNS |
| **Governance Bridge** | `governance_bridge.py` | Real `cain_omega_seal.py` issuance/redemption + MCPGate capability check + KILL switch | SQLite WAL redemption ledger + `decisions.jsonl` | Fail-closed on expired, replayed, forged, conflicting, killed, or ledger-error calls |
| **Engine 1: World-Model & Causal** | `engine1_world_model.py` | Bayesian SCM DAG posterior, active EIG intervention design, `do(X)` & counterfactual inference, CUSUM shift detection | Posterior over DAGs, Bayesian Ridge structural equations | Markov equivalence ambiguity (resolved via intervention), negative transfer on mismatched graphs |
| **Engine 2: Discovery & Judgment** | `engine2_discovery.py` | Autonomous 10-field question generation, VOI cost-aware stopping, flawed-proposal rejection | Epistemic uncertainty ledger, stopped/ceiling registry | High-cost unidentifiable traps, redundant probes (blocked by net-VOI ≤ 0 stop rule) |
| **Engine 3: Continual & Transfer** | `engine3_continual_learning.py` | Compositional capability/skill induction, applicability gating, consolidation, negative-transfer rollback | Versioned capability library + applicability centroids | Catastrophic forgetting (guarded by rehearsal/anchor), negative transfer (guarded by Mahalanobis gate + rollback) |
| **Engine 4: Recursive Self-Improvement** | `engine4_rsi.py` | Level 1–4 RSI, MAP-Elites QD archive, 10 equal-budget arms, G0→G3 multi-generation + fresh-salt replication | QD lineage archive, frozen parent hashes, population logs | Winner's curse, compute cheating, plateau, regression (guarded by equal-budget 2x control, population reporting, rollback) |
| **Engine 5: Collective Intelligence** | `engine5_collective.py` | 7 distinct specialist agents, Byzantine trimmed precision-weighted synthesis, disagreement-triggered probing | Specialist precision weights, Byzantine anomaly scores | Colluding/poisoned specialists, majority-vote groupthink (guarded by trimmed estimator + critic + Shapley ablation) |
| **Engine 6: Independent Truth** | `engine6_truth_evaluator.py` + `OFFLINE_VERIFIER.py` | Preregistration lock, sealed salts, paired statistics, 12 anti-deception probes, FAR/FRR measurement | Sealed salt hashes, audit logs | Self-confirming loop, seed cherry-picking, hidden compute (guarded by zero-import offline verifier) |
| **Engine 7: Persistent Memory** | `engine7_persistent_memory.py` | 5 signed hash-chained SQLite WAL stores (world models, skills, semantic facts, episodic cycles, failed hypotheses) | SQLite WAL DB (`grants_authority=False`) | Checkpoint corruption, memory poisoning, cross-tenant leak (guarded by Ed25519 + hash chain + tenant scope) |
| **Unified Cognitive Loop** | `unified_loop.py` | Runs full 15-stage governed research loop across all 7 engines | Signed 16-field episodic trace per cycle | Unverified cycle completion rejected; every execution requires OMEGA SEAL receipt |

## 3. Existing vs. Newly Integrated Components

- **Reused Directly (Production Code):** `platform-gateway/cain_omega_seal.py` (Ed25519 OMEGA SEAL `issue`, `verify`, `redeem`), `cain/jit_capability.py` / `cain/mcp_proxy.py` boundary semantics, `/app/data/traffic/traffic.db` (3.41M real HTTP hits), `clawx-site/rsi-claims.json`, `clawx-site/evidence/omega-publication-seals/`.
- **Peer Studies Cross-Referenced (Untouched):** `FRJ` (G4/G12), `GTX` (G6), `CLR` (G7/G8), `MSR` (G10/G11, running).
- **Newly Built Unified Organism:** `cain/maximum_frontier_organism/` and `research/maximum_frontier_organism/` — unifying all 7 intelligence engines under one governed loop and explicitly testing every gate G1–G16.
