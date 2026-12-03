# CAIN-42 KSR-22 — Forensic Reconstruction & Audit of KSR-21 (and KSR-18–KSR-20 Lineage)

- **Organization:** FIRME AI CORPORATION
- **System:** CAIN-42
- **Mission:** KSR-22 — Ultimate Supreme RSI Evolution Mission
- **Public Scientific Status:** `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED`
- **Audit Timestamp:** `2026-12-02T10:34:00Z`
- **Git HEAD at Audit:** `cb69f7decd857a831d70632ae4add3db07b22609` (`evolution-79`)

---

## 1. Executive Forensic Verdict on KSR-21

**KSR-21 HAS NOT ESTABLISHED RECURSIVE SUPERIORITY.**

At the start of KSR-22 (`2026-12-02T10:34:00Z`), an exhaustive inspection of the repository, git history, artifacts directory, OMEGA seal registry, and public web surfaces establishes the following verifiable facts:

1. **No Sealed Campaign or Results Exist for KSR-21:**
   - `artifacts/ksr21/` does **not** exist.
   - There is **no** KSR-21 preregistration, hypothesis registry, generation checkpoint, experimental result, negative result log, cost ledger, regression report, transfer report, independent evaluation, OMEGA seal, git commit, or public website/Hugging Face publication.
   - Only three uncommitted prototype source files exist in `cain/ksr21/`:
     - `cain/ksr21/__init__.py` (`81` bytes, SHA-256 `9db1e66e16d8419f541d18f4802e179020d06ac43d1786ab877de49e467519d7`)
     - `cain/ksr21/improver.py` (`13,344` bytes, SHA-256 `aac48ca911d4d28a7484352d54f67edd4d317b9d8694da4774aab39dbe54b6b6`)
     - `cain/ksr21/run.py` (`8,975` bytes, SHA-256 `a75e674de1bab2d162cf88c6a7c85fdd173409b7f32703c46728d4c08d061b04`)
2. **Runtime Crash in Default Mode:**
   - Executing `K21.run_k21(world, 120, gens=3, tag='full')` on `cain.ksr20.engine.World` immediately fails with:
     `AttributeError: 'set' object has no attribute 'items'`
     in `K21Improver._probe` (`cain/ksr21/improver.py` lines 252 & 263), which passes a Python `set` (`uh`) to `_gain`, whose implementation iterates `U.items()`.
3. **Uncharged Pre-Scoring Compute Confound:**
   - Even with selection disabled (`selection=False`, `memory=False`, `invention=False`), `_pool_shared`, `_pool_bank`, and `_pool_compose` call `direct_support(c, items, target_hashes)` across **all** ~1,500+ raw residuals **before** entering the evaluation budget loop, and **none** of those `direct_support` calls are charged to `stats["evals"]`.
   - Furthermore, verification re-checks (`verif`) are added *on top of* `remaining` rather than reserved inside `budget`, causing nominal 180-evaluation runs to report `193.2` charged evaluations while executing thousands of uncharged closure evaluations (`26.57s` for just 8 worlds).

---

## 2. Empirical Forensic Probe of KSR-21 Prototype vs KSR-20 Controls

Executed read-only on `probe_salt = "ksr22-forensic-audit-k21"` (`n = 8` worlds, 3 generations, nominal budget `60`/gen = `180` total):

| Arm | Sealed Train Mean | Sealed Transfer Mean | Reported Evals | Forensic Interpretation |
|---|---:|---:|---:|---|
| `k21_full` (default) | **CRASH** | **CRASH** | — | `AttributeError: 'set' object has no attribute 'items'` in `_probe` |
| `k21_no_sel` | `0.5990` | `0.2917` | `193.2`* | Confounded by uncharged `direct_support` pre-scoring + bank/compose |
| `k21_no_mem` | `0.5234` | `0.2188` | `192.9`* | Still `+0.0520` over `k20_diag` purely from uncharged pre-scoring! |
| `k21_no_inv` | `0.5234` | `0.2188` | `192.9`* | Identical to `k21_no_mem`; proves uncharged pre-scoring leak |
| `k20_frozen` (`pair,4,1`) | `0.3594` | `0.1771` | `179.6` | Cleanly charged baseline |
| `k20_diag` (`shared,4,2`) | `0.4714` | `0.2083` | `180.0` | Cleanly charged failure-diagnosis baseline (`+0.1120` vs frozen) |
| `k20_2x` (`pair,4,1`, 2×) | `0.5130` | `0.2448` | `360.0` | Cleanly charged 2× compute control |

*\*KSR-21 reported evals exclude thousands of uncharged `direct_support()` calls inside `_pool_shared`, `_pool_bank`, `_pool_compose`, and `diagnose()`.*

---

## 3. Historical Lineage Reconciliation (KSR-18 → KSR-19 → KSR-20 → KSR-21)

- **KSR-18 (SEALED `OMEGA-000001628 ALLOWED`, commit `d227b0044`):** 48 model-authored held-out tasks, `45W/3L` vs linear, `47W/1L` vs random-128, `47W/1L` vs random-256, `7/7` Holm, `$0.125766` API, `0` external reproductions.
- **KSR-19 (Uncommitted/Unsealed diagnostic audit):** Reproduced all 48 KSR-18 scores exactly, but demonstrated that ridge fitting alone explained `47W/1L` vs raw random; against ridge-fitted random, the KSR-17/18 engine beat `1x` (`36W/12L`, `p = 3.6e-4`) but **failed to reliably beat `2x` ridge-fitted random** (`30W/18L`, `p = 0.056`) while consuming `~22x` wall-clock (`24.4s` vs `1.13s`/task) due to `204.5` uncharged SymPy-pruned candidates per task. KSR-19's own multi-generation meta-improver promoted `0/5` generations (`gen 2..6`).
- **KSR-20 (Preregistered/Running/Unsealed):** Moved to a deterministic `Z/64` permutation-composition world with exact evaluation charging. Pilot runs confirmed failure diagnosis (`shared,4,2`) beats frozen (`pair,4,1`), **but** genome meta-selection (`B_modified`, `G_full_recursive`) lost to compute-matched controls, and scalar support memory (`MEM_causal` vs `MEM_shuffled`) produced **zero gain**.
- **KSR-21 (Prototype/In-Progress/Unsealed):** Attempted causal diagnosis + failure bank + depth-2 compose + held-out mode probe, but remained unsealed, crashed in default selection mode, and leaked uncharged compute during pool construction.

---

## 4. Primary Unresolved Bottlenecks Driving KSR-22 Design

1. **B1 — Hidden / Uncharged Compute Leaks:** Every single candidate evaluation, pre-score, probe, and verification check MUST flow through a single auditable `CostMeter` with zero uncharged pre-ranking.
2. **B2 — Closed Operator Vocabulary (No True Algorithm Invention):** KSR-20/21 only picked from 3 hardcoded strings (`pair`/`residual`/`shared` or `shared`/`bank`/`compose`). KSR-22 must synthesize **structurally distinct AST algorithm programs** over an atomic algebraic & search grammar, enforcing a strict structural novelty threshold so parameter tweaks are rejected.
3. **B3 — Shallow Object World:** Depth-2 closure over 2-step motifs lets 1-hop quotients saturate early. KSR-22 must introduce hard compositional regimes (depth-3/4 chains, conjugates $g^{-1} m g$, commutators $[a,b]$, inverses/powers) plus **unseen cross-domain substrates** (reversible Boolean circuits and 2D torus grid automata).
4. **B4 — Missing Verified Self-Modification Pipeline:** KSR-22 must enforce `PROPOSE → REVIEW → SANDBOX → TEST → COMPARE → AUTHORIZE → ADMIT → MONITOR` with Ed25519 JIT single-use capability tokens, immutable baseline checkpoints, and automatic rollback.
5. **B5 — Undifferentiated Flat Memory:** KSR-22 must implement separated **episodic, semantic, procedural, causal, and research** memory partitions and directly measure forgetting, interference, contamination, retrieval errors, and obsolete-knowledge retention under regime shift.
6. **B6 — No Self-Directed Curriculum:** KSR-22 must autonomously select training regimes based on capability gaps, prerequisites, learning progress, VoI, cost, and regression risk, and benchmark against random, fixed, human-designed, and compute-matched curricula.
7. **B7 — No Mechanism Composition Engine:** KSR-22 must test pairwise, multi-mechanism, and cross-lineage combinations with Shapley/ablation attribution to measure synergy vs. redundancy vs. negative interference.
8. **B8 — Insufficient Generation Horizon:** 3 generations cannot separate static one-shot improvement from true recursive compounding. KSR-22 will run **7 generations** and directly measure whether later generations produce better improvements (higher delta-per-eval and meta-improver efficacy) than earlier generations.
9. **B9 — External Reproduction = 0:** KSR-22 will ship a zero-API-cost, bit-exact standalone reproduction package and offline verifier, while honestly recording external reproduction status as `EXTERNAL_REPRODUCTION_PENDING` until an outside reviewer completes validation.
