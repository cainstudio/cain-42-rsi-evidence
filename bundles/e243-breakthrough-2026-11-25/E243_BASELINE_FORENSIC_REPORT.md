# E243 — Baseline Forensic Inheritance Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Entity:** FIRME AI CORPORATION (California Corporation, SoS No. B20260464845)  
**Canonical Identity:** CAIN-42 is an AGI–RSI research organism.  
**Branch / Parent Commit:** `evolution-79` @ `03f3fbb5e`

---

## 1. Forensic Verification of E240 Baseline (All Re-Executed Prior to Code Changes)

| Check | Exact Command | Exit Code | Verified Output |
|---|---|---|---|
| E240 Offline Bundle Verifier | `python3 -I clawx-site/evidence/e240-unified-organism-2026-11-25/verify_e240_offline.py clawx-site/evidence/e240-unified-organism-2026-11-25` | `0` | **17/17 PASS**, 24/24 witnesses re-executed, Merkle `9e0cb8fddcc0c9aab18cf2768176b23d4687ccc83c9c6e106c0207426e42bf94`, verdict `UNIFIED_GOVERNED_ORGANISM_PARTIAL` |
| E240 OMEGA Publication Seal (`OMEGA-000000180`) | `python3 -I clawx-site/evidence/omega-publication-seals/verify_omega_seal.py clawx-site/evidence/omega-publication-seals/seals/e240-unified-organism-2026-11-25.json --keys clawx-site/evidence/omega-publication-seals/pinned-keys.json` | `0` | `EXPIRED_AUTHENTIC` (`authentic YES`, `verdict: ALLOWED`, `authorizes: true`, `decision_id: fd_17bfb7b0951d4ff08ba728b4`, 30s redemption window ended `2026-11-25T01:49:07Z`) |
| E240 Practice-Salt Test Suite | `python3 -m pytest -q tests/test_e240_organism.py` | `0` | **5 passed in 19.12s** |

---

## 2. Sibling Evolution Preservation & Namespace Selection

Forensic inspection of the repository commit graph and `clawx-site/evidence/omega-publication-seals/INDEX.json` established:
- **E240 (`OMEGA-000000180`)**: Freeze `61454fd16` (`2026-11-25T01:32:31Z`) → Published `21c12307a` (`2026-11-25T01:50:16Z`). Unified 15-subsystem organism, 6/9 hypotheses supported, 15 PASS / 2 PARTIAL / 3 FAIL across G01–G20.
- **E241 (`OMEGA-000000179`, OpenCode session)**: Sealed `fe8331d4f` / `eb03a9bb0` (`2026-11-25T01:46:45Z`). Model-written sandboxed selectors (negative result preserved).
- **E242 (OpenCode session)**: Preregistration frozen `1074ca40d` (`2026-11-25T01:54:49Z`). Out-of-distribution selector transfer.
- **E236 (`OMEGA-000000175`), E237 (`OMEGA-000000170`), E238, E239**: Preserved completely untouched.

**Preservation Rule Enforced:** Because sealed evidence is immutable, this follow-on campaign executes cleanly in the **E243** namespace (`EVOLUTION243_COORDINATION.md`, commit `03f3fbb5e`), directly attacking every E240 weakness without mutating any E236–E242 file.

---

## 3. Exact E240 Weaknesses & Ceilings Attacked by E243

1. **Knowledge Retention (E240 H01 = NOT_SUPPORTED):** Beat Naive (`122/240 vs 98/240`, Holm `p=2.1e-4`) and rejected 60/60 poison, but tied Replace (`122 vs 119`) and 2× Compute (`122 vs 118`) on shallow depth-4/5 tasks → **E243 Track A** compares **10 memory policies + 2× Compute** on 8-stage depth-6 hierarchical tasks with environment shifts & poisoning.
2. **Cross-Domain Knowledge Transfer (E240 H02 = NOT_SUPPORTED):** Raw direction favored aligned transfer (`57/120` vs `44–49/120`, raw `p=0.0073`), but missed 21-contrast Holm (`p=0.051`) → **E243 Track B** expands to a **10-scenario transfer matrix across 6 domains** (adding unseen **Domain 6: Boolean Circuit Logic `bool_circuit`**) including misleading/negative transfer traps.
3. **Discovery Ceiling (E240 H04 = 72/72 saturated):** Deterministic noise-free 64-law space hit ceiling → **E243 Track C** introduces **256 noisy (12% flip), confounded, partially misspecified laws** with an **Independent Falsifier**, comparing 7 policies including E240's deterministic engine.
4. **Causal Intervention Selection (E240 H05 = NOT_SUPPORTED):** Beat Obs-Only (`p=3.5e-5`) and Shift Repair (`p=2.5e-4`), but tied Random Interventions (`p=0.30`) on small 6-node DAGs → **E243 Track D** scales to **12-node SCMs with hidden confounders, heterogeneous intervention costs, delayed pathways, and scarce intervention budget (4/11 nodes)**, testing Causal-Graph + EIG vs Random Interventions directly.
5. **Recursive Research Improvement (E240 H06 caveat):** Archive (`70/144`) beat Frozen G0 (`47/144`) & 2× G0, but Greedy (`77/144`) and Random (`74/144`) matched/edged Archive on the unimodal 10-scalar genome → **E243 Track E** tests **9 comparison groups** across **5 generations** on a rugged coupled multi-module research-procedure space with error-diagnosis credit assignment.
6. **Collective Ablation (E240 H07):** Strong `108/108` vs `20/108` result lacked full component ablation → **E243 Track F** decomposes across **10 compute-matched & communication-aware team structures** including Byzantine/adversarial team members and calibration (Brier/ECE).
7. **Persistence & Adversarial Scientific Integrity:** **E243 Track G** extends to 8 OS-process & partial-commit/corruption drills; **E243 Track H** introduces a dedicated **19-attack Adversarial Scientific Integrity Lab** trying to make CAIN falsely claim improvement.
