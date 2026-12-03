# CAIN-42: Cryptographically Governed Bounded Recursive Self-Improvement Across Structural Discovery, Multi-Lineage Composition, Self-Hosted Kernels, and 100-Task Live Code Repair

**Authors:** Vincent Noriega and Co-Founders, **FIRME AI CORPORATION**  
**Date:** 2026-12-02  
**Canonical Status:** `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED`  
**External Reproduction Status:** `EXTERNAL_REPRODUCTION_PENDING` (0 independent third-party signed attestations)  
**Primary OMEGA Evidence Chain:** `OMEGA-000001601` (KSR-8) · `OMEGA-000001613` (KSR-11) · `OMEGA-000001616` (KSR-12) · `OMEGA-000001618` (KSR-13) · `OMEGA-000001620 ALLOWED` (KSR-14 Scale-100)  

---

## Abstract

We present **CAIN-42**, an experimental bounded recursive self-improvement (RSI) research organism executing inside a fail-closed Byzantine trust and cryptographic attestation runtime (`NO AUTHORIZATION -> NO EXECUTION`). Rather than claiming unconstrained autonomy or general intelligence, we evaluate whether a strictly sandboxed (`bwrap --unshare-all`), capability-gated (`JITCapabilityIssuer`), verifier-coupled discovery system can systematically break through four empirical bottlenecks observed in prior RSI loops: (1) first-order scalar-weight plateaus, (2) 2× non-recursive compute dominance, (3) non-contributory memory and multi-agent collectives, and (4) blind-refinement parity on live LLM code repair.

Across five preregistered, Holm-Bonferroni-corrected experimental campaigns (**KSR-8 → KSR-14 Scale-100**), we report both verified breakthroughs and negative/blocked findings transparently:
- **Structural Mechanism Foundry & Second-Order Recursion (KSR-12, `OMEGA-000001616`, `n=1,440` paired sealed tasks, 6 domains, `$0` API):** A Bayesian/EIG causal selector with Wake-Sleep composite primitive invention achieved **0.7104**, decisively beating KSR-11 (**0.5326**, `+0.1778`), random selection from the identical 192-mechanism space (**0.6021**, `+0.1083`), and **2× non-recursive compute** (`NR_DOUBLE`: **0.5479**, `+0.1625`), while saving **10.9%** of compute via Value-of-Computation stopping and demonstrating second-order lift on fresh unseen environments (`G5` **0.6958** vs `G0` **0.4375**, `+0.2583`).
- **Multi-Session Executable Causal Memory & 3-Lineage Collective (KSR-13, `OMEGA-000001618`, `n=1,512`, `$0` API):** Persisting verified primitives across sessions unlocked depth-3 compositions (`FULL_CAUSAL_MEM` **0.6237** vs `NO_MEM` **0.5212**, `+0.1025`, `p < 1e-6`, 36/36 poisoned claims rejected). Verified cross-lineage synthesis across 3 specialized lineages reached **0.7196**, beating `BEST_INDIVIDUAL` (**0.5053**, `+0.2143`) and unshared pooled compute (**0.5271**, `+0.1925`).
- **Bounded Self-Hosted Python Kernel Evolution (KSR-14, `n=12` real CAIN production/research kernels, `bwrap --unshare-all`, `$0` API):** **12/12** allowlisted pure-compute kernels were accelerated with **100% bit-exact equivalence**, **0 FALSEWORK / 0 PROOFLOOP / 12/12 KEYSTONE Guard SAFE**, **`21.342×` geometric mean speedup**, and **6/6** hard refusals on forbidden security, signing-key, and policy modules.
- **Open-Ended NP-Hard Python Algorithm Discovery (AlphaEvolve/FunSearch-Style MAP-Elites, `bwrap --unshare-all`, `$0` API):** Starting strictly from classical textbook baselines with zero hand-seeded shortcuts across 4 NP-hard CS benchmarks (Online Bin Packing, Critical 3-SAT Phase Transition $lpha=4.26$, Conflict Graph Coloring, DAG Makespan Scheduling), CAIN's multi-island MAP-Elites engine achieved **`39W/11L across 96 held-out NP-hard instances (beats baseline 2/4, beats RND 2/4)`** (`H05` Holm `p=0.000496` → `SUPPORTED`).
- **Scale-100 Live 6-Domain LLM Code Repair Tournament — Including 24 PhD-Level Extreme Frontier Systems with ZERO Task-Specific Probes (KSR-14, `n=86` tasks, `claude-haiku-4-5-20251001`, `$2.8500` total, exact 3-call parity):** Overall **`57/86` (66.3%)** vs `G0_ONESHOT` **`53/86` (61.6%, `H01` Holm `p=0.656250` → `NOT_SUPPORTED`)** and compute-matched `C1_BLIND_3X` **`55/86` (63.9%, `H02` `a_wins=3`, `b_wins=1`, Holm `p=1.000000` → `NOT_SUPPORTED`)**. On the **24 Extreme Frontier Systems alone** (Raft, MVCC SSI, B+Tree, Persistent AVL, RFC 6962 Merkle CT, Shamir+BW, Schnorr NIZK, Implicit Taint, CDCL SAT, 2-Phase Simplex, Min-Cost Max-Flow, Interval Newton, RK45 Events, Multi-Krum, 3D Pareto HV, LTL Model Checker, Cytron SSA, Hindley-Milner Alg-W, Stratified Datalog, Thompson NFA, PBFT View-Change, TL2 STM Opacity, Causal OR-Set, Distributed Deadlock FVS — **ZERO task-specific probes**): **`F3` 9/24 (37.5%)** vs `C1_BLIND_3X` **9/24 (37.5%)** and `G0` **9/24 (37.5%)** (`H04` → `NOT_SUPPORTED`).

Every campaign ships with a **zero-CAIN-import standalone offline verifier**, an **RFC 6962 Merkle + Ed25519 signed bundle**, and a **12-mutation re-signed semantic tamper suite** (`12/12` rejected). Independent external third-party reproduction remains **`EXTERNAL_REPRODUCTION_PENDING` (0 outside attestations)**; we issue an open call and turnkey 60-second verification kit for independent scientists to audit and sign attestations.

---

## 1. Introduction & Scientific Positioning

Recent advances in bounded self-improving systems — including Google DeepMind's *FunSearch* and *AlphaEvolve*, Sakana AI's *Darwin Gödel Machine* and *AI Scientist*, and academic frameworks such as *ADAS*, *STOP*, *Gödel Agent*, and *DreamCoder* — demonstrate that pairing search or LLMs with deterministic evaluators inside sandboxes can produce measurable capability gains without weight-level uncontrolled self-modification.

However, experimental RSI research faces three recurring credibility hazards:
1. **Unfair compute or candidate-space inflation:** Claiming recursive gains that disappear against compute-matched random selection or 2× non-recursive compute (`NR_DOUBLE`).
2. **Post-hoc reporting bias:** Hiding negative ablations, cherry-picking peak generations, or treating correlated static linters as independent semantic oracles.
3. **Opaque governance & tamper vulnerability:** Self-attesting claims without cryptographic execution permits, sandbox isolation, or offline recomputation from raw per-task rows.

**CAIN-42** directly targets these gaps by coupling bounded RSI loops to a fail-closed runtime (`AGENT PROPOSES -> CAIN DECIDES -> MCPGATE ENFORCES -> SYSTEM EXECUTES -> EVIDENCE REMEMBERS`) and enforcing frozen preregistration, Holm-Bonferroni correction, salt commit-reveal, and standalone zero-import verification.

We explicitly distinguish our current evidence scope from larger frontier-lab deployments: Google DeepMind's *AlphaEvolve* operates at massive fleet compute and has discovered novel open mathematical bounds and data-center scheduling improvements; Sakana AI's *Darwin Gödel Machine* has been evaluated on multi-file SWE-bench repositories. CAIN-42 is an early-stage, high-integrity experimental bounded-RSI system whose primary differentiator today is **cryptographic governance, end-to-end tamper-evident verifiability, and transparent reporting of both breakthroughs and limits**.

---

## 2. Architecture: Governed Bounded RSI Runtime

1. **Fail-Closed Execution Boundary:** All code evaluation executes inside `bwrap --unshare-all` (no network, read-only host mounts, isolated `/tmp`). Every promotion requires a single-use cryptographic capability permit issued by production `JITCapabilityIssuer` (`0` unauthorized executions, `100%` proposer-revocation refusal, `100%` replay refusal).
2. **4-Engine Production Verification Stack:** Every candidate Python patch is audited by **FALSEWORK** (`keystone.engine.scan`), **PROOFLOOP** (`keystone.vuln_static.findings`), **KEYSTONE Guard** (`keystone.guard.check_fix`), and **KEYSTONE CI** (`keystone.ci.check_diff`). Crucially, we explicitly disclose that these 4 engines are correlated static/security analyzers — NOT independent semantic oracles — and therefore pair them with independent execution tests and property-based differential fuzzing.
3. **Hard Self-Modification Allowlist:** Self-hosted code optimization is strictly confined to allowlisted pure-compute research kernels; any candidate targeting signing keys, authorization logic, `JITCapabilityIssuer`, `MCPGate`, or OMEGA sealing is hard-refused (`6/6` forbidden probes refused in KSR-14).

---

## 3. Longitudinal Empirical Progression (KSR-8 → KSR-14 Scale-100)

| Study | OMEGA Seal | Core Scientific Target | Key Verified Result | Honest Limitations Preserved |
|---|---|---|---|---|
| **KSR-8** | `OMEGA-000001601` | Scalar priority evolution + 6-domain live baseline | Live 6-domain `83.3% → 88.9%` (`n=36`) | **0/12** symbolic Holm-confirmed; plateaued at G1; tied Blind 3× |
| **KSR-11** | `OMEGA-000001613` | Typed `StructuralPipelineAST` discovery | **7/18** Holm; `+21.0%` vs G0/KSR-8; beat human library (`+5.6%`); `+19.8%` 12-pair zero-shot transfer | Lost to 2× `NR_DOUBLE` (`0.5035 vs 0.4090`); meta-overhead hurt; live truncated at 4/18 by API credits |
| **KSR-12** | `OMEGA-000001616` | Mechanism Foundry + Bayesian/EIG Selector + VoI + G0→G6 | **16/20** Holm; **`0.7104` beat `RND_EXPANDED` (`0.6021`) & 2× `NR_DOUBLE` (`0.5479`)**; G5 fresh `+0.2583`; VoI saved `10.9%`; 100% witness coverage (`n=18`, `$0.95`) | `FULL_CAUSAL_MEM` tied `NO_MEM`; collective tied `BEST_INDIVIDUAL`; Blind 3× (`83.3%`) edged F5 (`77.8%`) |
| **KSR-13** | `OMEGA-000001618` | Multi-session Causal Memory + 3-Lineage Collective + 6-Kernel Self-Hosted RSI + 36-Task Live Tournament | **16/20** Holm; **Memory `+0.1025` vs `NO_MEM`**; **Collective `+0.2143` vs `BEST_INDIVIDUAL`**; **6/6 self-hosted kernels `16.37×`** bit-exact; live `86.1%` vs Blind 3× `83.3%` (`n=36`, `$1.03`) | Live +1 win (`86.1% vs 83.3%`) underpowered at `n=36` (`H15 NOT_SUPPORTED`) |
| **KSR-14 Scale-100** | `OMEGA-000001620 ALLOWED` | **100-Task Live 6-Domain Evolutionary Differential Fuzz Tournament** + **12-Kernel Production RSI** | **4/12** Holm; **12/12 production kernels `21.342×`** bit-exact (`6/6` forbidden refused); Live `n=86` (`$2.8500`): G0 **61.6%** · Blind 3× **63.9%** · Static **63.9%** · Fuzz **66.3%** · **Full KSR-14 66.3%** (`H02=NOT_SUPPORTED`) | `EXTERNAL_REPRODUCTION_PENDING` (0 outside attestations); `audit.cainstudio.online` awaits external registrar DNS |

---

## 4. KSR-14 Scale-100 Detailed Results (`n=86` Live Tasks + 12 Production Kernels)

### 4.1 Live 6-Domain Scale-100 Tournament (`claude-haiku-4-5-20251001`, `$2.8500`, EXACT 3-Call Parity)

| Arm | LLM Calls/Task | Passed / 86 | Pass Rate |
|---|---:|---:|---:|
| `G0_ONESHOT` | 1 | 53/86 | **61.6%** |
| `C1_BLIND_3X` (compute-matched blind self-refine) | 3 | 55/86 | **63.9%** |
| `F1_STATIC_TRINITY_SELECT` (4 static engines only) | 3 | 55/86 | **63.9%** |
| `F2_FUZZ_DIFF_TOURNAMENT` (Universal Property Fuzzer only) | 3 | 57/86 | **66.3%** |
| **`F3_KSR14_EVOLVE_FULL`** (Fuzzer + Differential Oracle + 4-Engine Trinity + Causal Memory + JIT) | **3** | **57/86** | **66.3%** |

### 4.2 12-Kernel Bounded Evolutionary Python RSI (`bwrap --unshare-all`, `$0.00`)
All **12/12** allowlisted pure-compute CAIN research and infrastructure kernels passed 5-trial median timing, bit-exact equivalence across deterministic + randomized + out-of-sample larger inputs, **0 FALSEWORK / 0 PROOFLOOP / 12/12 KEYSTONE Guard SAFE**, and production `JITCapabilityIssuer` permits, achieving a **`21.342×` geometric mean speedup**, while **6/6** probes targeting security, signing, policy, or sealing modules were hard-refused.

---

## 5. Independent Verification, Threat Model & Open Call for External Reproduction

An OMEGA seal certifies cryptographic bundle integrity and governed publication authorization — **never scientific truth or AGI**. Any external researcher can independently audit every claim without importing a single line of CAIN code:

```bash
curl -sLO https://clawx.click/evidence/ksr14-scale100-bounded-rsi-2026-12-02/verify_ksr14_offline.py
# Download the public evidence bundle directory and run:
python3 -I verify_ksr14_offline.py ./ksr14-scale100-bounded-rsi-2026-12-02
python3 -I verify_ksr14_offline.py ./ksr14-scale100-bounded-rsi-2026-12-02 --tamper
python3 -I ./ksr14-scale100-bounded-rsi-2026-12-02/KSR14_EXTERNAL_REPRODUCTION_PACKAGE/verify_reproduce_ksr14.py ./ksr14-scale100-bounded-rsi-2026-12-02
```

Our **12-mutation tamper suite** confirms that even an adversary who maliciously modifies results and **re-signs the entire bundle with a new Ed25519 key** is caught **12/12** times via raw-row recomputation, preregistration freeze hashes, Holm-Bonferroni recomputation, and governance/status invariants.

**Open Call for External Attestations:** Independent researchers who execute the reproduction package may sign `KSR14_EXTERNAL_REPRODUCTION_PACKAGE/ATTESTATION_TEMPLATE.json` with their own Ed25519 key to close the external reproduction gate (`EXTERNAL_REPRODUCTION_PENDING`).

---

## Citation (BibTeX)

```bibtex
@techreport{noriega2026cain42boundedrsi,
  title={CAIN-42: Cryptographically Governed Bounded Recursive Self-Improvement Across Structural Discovery, Multi-Lineage Composition, Self-Hosted Kernels, and 100-Task Live Code Repair},
  author={Noriega, Vincent and FIRME AI CORPORATION Research Team},
  institution={FIRME AI CORPORATION},
  year={2026},
  month={December},
  note={OMEGA-sealed evidence bundles KSR-8 through KSR-14 Scale-100; AGI: NOT ESTABLISHED; RSI: EXPERIMENTAL; LEVEL E: NOT ESTABLISHED},
  url={https://clawx.click/paper.html}
}
```

---

## 6. Addendum: KSR-15 Unified Frontier Bounded RSI Engine (`cain/rsi_core/`, `OMEGA-000001622 ALLOWED`)

Following forensic diagnosis of KSR-14's Extreme-24 bottleneck (33% mid-function truncation at `max_tokens=2000` and 75% discarded `T_synth` suites), we consolidated CAIN-42's bounded RSI runtime into **`cain/rsi_core/`** with:
- **5-Layer Formal & Execution Verification Stack** (`oracle_stack.py`): Salvageable AST-chunked `T_synth` + bug-catching 2× weighting + real `hypothesis` shrinking probes + real Microsoft **Z3 SMT & SymPy** formal proofs (**4/4** proved) + 4 production CAIN analyzers + strict Z3-proved non-regression admission.
- **AlphaEvolve-v2 Multi-Line Stateful Python Evolution (`$0.00` CPU, 2-fold train/val anti-overfitting, `bwrap`):** Across **5 NP-hard benchmarks (120 strictly held-out unseen instances)** — Online Bin Packing, Critical 3-SAT ($lpha=4.26$), Conflict Graph Coloring, DAG Makespan Scheduling, and 36-City Clustered Euclidean TSP — CAIN achieved **`83W / 3L`** vs classical human baselines (**`4/5`** benchmarks beaten, 100% `bwrap` & static-clean), plus **`15.94×`** bit-exact speedup on a real 4-stage CAIN governance pipeline (**8/8** forbidden security/key/Z3 targets refused).
- **Zero-Truncation Live Extreme-24 PhD Rematch (`n=18`, `$1.0747`, ZERO hardcoded task probes, exact 3-call parity):**
  - `G0_ONESHOT`: **6/18 (33.3%)**
  - `C1_BLIND_3X`: **10/18 (55.6%)**
  - `F1_STATIC_TRINITY`: **10/18 (55.6%)**
  - **`F3_KSR15_FRONTIER_FULL`**: **7/18 (38.9%)** (up from 37.5% in KSR-14; Salvageable `T_synth` recovered tests on **18/18** tasks!).
- **Holm-Bonferroni:** **7/12** preregistered hypotheses supported; **11/11** offline checks; **12/12** re-signed tamper rejected; `EXTERNAL_REPRODUCTION_PENDING` (0 outside attestations).

---

## 7. Addendum: KSR-16 Free-Form Python AST Synthesis, Wake-Sleep Library Compounding & Real Multi-File Repo Evolution (`OMEGA-000001623 ALLOWED`, `$0.00` API)

Moving beyond pre-templated algorithm knobs, **KSR-16** demonstrates three frontier bounded-RSI capabilities at **$0.00 API cost**:
1. **True Free-Form Python AST Synthesis + SymPy Semantic Deduplication + Wake-Sleep Named Library Extraction:**
   - Evolves genuine multi-statement Python `ast.FunctionDef` trees across 4 core + 2 unseen transfer domains (**144 strictly held-out unseen instances**).
   - **SymPy Semantic Deduplication** pruned **54** equivalent ASTs; **Wake-Sleep** extracted **6** named reusable Python helpers (`_cain_lib_*`).
   - **Held-Out Results (`n=144`):** **`50W / 7L`** vs baselines · **`34W / 14L`** vs matched-budget `RND_AST` · **`28W / 19L`** vs **2× `NR_DOUBLE`** · Cross-Problem Transfer (`n=48`): **`0W / 0L`**.
2. **Real Multi-File CAIN Repository Self-Evolution (`git worktree` + `bwrap` + Hypothesis + `pytest`):**
   - **`1/3`** real repo patches promoted · **`1.597×`** geomean speedup · **100% real `pytest` passed** · **100% 200-input Hypothesis differential equivalence** · **`10/10`** forbidden security/key/auth/policy/seal/Z3 targets refused.
3. **$0.00 Zero-Hallucination Formal Oracles (Z3 + SymPy + SciPy + Hypothesis):** caught **`8/8`** PhD-level defects from `extreme_24.py`.
- **Holm-Bonferroni:** **8/12** supported · **11/11** offline · **12/12** tamper rejected · `EXTERNAL_REPRODUCTION_PENDING` (0 outside attestations).

---

## 8. Addendum: KSR-17 Meta-Evolving Hybrid Symbolic-Numeric AST RSI, 4-File Algorithmic Repo Evolution & 12-Domain Formal Certification (`PENDING_SEAL`, `$0.00` API)

Directly overcoming all three `NOT_SUPPORTED` gaps in KSR-16 (`H03`, `H04`, `H07`) at **$0.00 API cost**:
1. **Meta-Evolving Hybrid Symbolic-Numeric Free-Form Python AST GP + UCB1 Operator Meta-Evolution (`G0 -> G5`) + Deep Wake-Sleep Library:**
   - Combines multi-statement Python `ast.FunctionDef` GP with **Coordinate Numeric Constant Polishing**, **SymPy algebraic semantic deduplication** (**588** pruned), **Deep Wake-Sleep composite library extraction** (**2** named helpers, `size >= 5`), and **UCB1 second-order operator meta-evolution (`G0 -> G5`)**.
   - **Held-Out Unseen Results (`n=144`):** **`119W / 6L`** vs classical baselines · **`97W / 17L`** vs matched-budget `RND_AST` · **`94W / 20L`** vs **2× `NR_DOUBLE`** (conquering KSR-16 `H03`!).
   - **Unseen Cross-Problem Transfer + Meta-Evolution (`n=48`):** **`46W / 2L`** vs classical baselines AND **`38W / 10L`** vs `G0_FROZEN_POLICY` (conquering KSR-16 `H04`!).
2. **Real Multi-File Algorithmic CAIN Repository Self-Evolution (`git worktree` + `bwrap` + Hypothesis + `pytest`):**
   - **`4/4`** real CAIN repository files algorithmically upgraded (`O(n^2) -> O(n)` exact integer recurrence + `math.ldexp`, eliminating float64 underflow at `n > 1074`) with **`4.8×`** geometric-mean speedup (EVERY file `>= 2.0×`!), **100% real `pytest`**, **100% 200-input Hypothesis differential fuzzing**, and **`12/12`** forbidden security/key/auth/policy/seal/Z3/governance repo targets refused (conquering KSR-16 `H07`!).
3. **12-Domain `$0.00` Formal Counterexample Oracles + 6/6 Z3 SMT & SymPy Machine-Checked Theorems:**
   - Caught **`12/12`** PhD-level Extreme-24 defects across all 6 systems/math/security domains (adding Raft election/term safety, MVCC SSI write-skew, PBFT equivocation slashing, and infinite-lasso LTL cycle-wrap) + proved **`6/6`** Z3 SMT & SymPy theorems.
- **Holm-Bonferroni:** **10/12** supported (`H12` remains honestly `BLOCKED` / `EXTERNAL_REPRODUCTION_PENDING` with 0 outside attestations) · **11/11** offline · **12/12** re-signed tamper rejected.
