# E245 — Forensic Repository & Baseline Reproduction Report (E240–E244)

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Entity:** FIRME AI CORPORATION · **Branch / Parent:** `evolution-79` @ `2da749d53`

---

## 1. Repository & Sibling Evolution Ancestry (No Assumption from Evolution Numbering)

Forensic inspection of git history (`evolution-79`) and `clawx-site/evidence/omega-publication-seals/INDEX.json` verified two parallel autonomous tracks sharing branch `evolution-79` via path-scoped commits:
- **Antigravity Unified Organism Track:** `E240` (`OMEGA-000000180`, `61454fd16 → 21c12307a`) → `E243` (`OMEGA-000000184`, `a0a881d4c → 6c14d2535`) → **`E245`** (`2da749d53`, this campaign).
- **OpenCode Model-Policy Track (Preserved Completely Untouched):** `E241` (`OMEGA-000000179`, model-written selectors), `E242` (`OMEGA-000000182`, OOD selector transfer), `E244` (`OMEGA-000000185`, integer-vector policy).

Because E244 was already sealed (`79c13c419`, `OMEGA-000000185`) prior to this run, E236–E244 are preserved immutably and this Recursive Research Intelligence Breakthrough executes cleanly in the **E245** namespace.

## 2. Independent Verification & Raw Statistical Recalculation of E243 & E240

| Verification Target | Command | Exit | Verified Result |
|---|---|---|---|
| E243 Offline Verifier | `python3 -I clawx-site/evidence/e243-breakthrough-2026-11-25/verify_e243_offline.py ...` | `0` | **18/18 PASS**, 24/24 witnesses re-executed, Merkle `92e8c55ffeb588b5...` |
| E240 Offline Verifier | `python3 -I clawx-site/evidence/e240-unified-organism-2026-11-25/verify_e240_offline.py ...` | `0` | **17/17 PASS**, 24/24 witnesses re-executed, Merkle `9e0cb8fddcc0c9aa...` |
| E243 OMEGA Seal | `python3 -I ...verify_omega_seal.py seals/e243-breakthrough-2026-11-25.json --keys pinned-keys.json` | `0` | `EXPIRED_AUTHENTIC` (`authentic YES`, `verdict ALLOWED`, window ended `02:25:51Z`) |
| Raw Statistical Recalc | Exact paired McNemar & Wilcoxon from `artifacts/e243/E243_RUN_REPORT.json` raw hits | `0` | **4/4 exact match (`< 1e-12` diff)** across H01, H02, H05, H06 |

## 3. Explicit Gate-to-Hypothesis Reconciliation (E243 `7/9` vs `16 PASS / 2 PARTIAL / 2 FAIL`)

| E243 Gate | Status | Mapped Hypothesis / Engineering Basis |
|---|---|---|
| `G09` | **FAIL** | `H06_recursive_research_improvement` = `NOT_SUPPORTED` (`80/162` vs E240 `94/162`, Greedy `82/162`) |
| `G10` | **PASS** | Engineering tracking gate: 5-gen sealed tracking achieved `[2,2,2]` positive steps from G0 (distinct from H06 champion superiority) |
| `G11` | **PARTIAL** | Composite shift generalization: `H03` SUPPORTED, `H05` composite NOT_SUPPORTED |
| `G12` | **FAIL** | `H05_causal_intervention_superiority` = `NOT_SUPPORTED` (beat Random `Holm p=0.00142` & Shift `p=0.00281`, missed Obs-Only `Holm p=0.1306`) |
| `G17` | **PARTIAL** | Standalone offline verifier `18/18 PASS`, external third-party auditor BLOCKED |

**Logged Narrative Discrepancy (Preserved Without Editing Sealed E243):** The E243 chat summary inadvertently typed `G10, G17 PARTIAL`, whereas the authoritative sealed `E243_ACCEPTANCE_REGISTRY.json` recorded `G11, G17 PARTIAL` and `G09, G12 FAIL`. Recorded transparently here as an immutable forward correction.
