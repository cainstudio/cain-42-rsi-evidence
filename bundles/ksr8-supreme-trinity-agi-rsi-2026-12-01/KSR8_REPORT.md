# CAIN-42 KSR-8 Supreme Unified AGI–RSI Evolution Report

**Entity:** FIRME AI CORPORATION  
**Status:** **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**  
**Overall Classification:** `PARTIAL_OR_NOT_SUPPORTED` (0/12 preregistered hypotheses confirmed after Holm-Bonferroni correction)  
**External Reproduction:** `EXTERNAL_REPRODUCTION_PENDING` (0 outside signed attestations)

## Scientific Acceptance Gates (Independent Evaluation — Gates A–K)

| Gate | Capability | Verdict | Empirical Basis |
|---|---|---|---|
| A | Autonomous research-question discovery | **NOT_SUPPORTED** | Autonomously generated 6 non-prescribed EIG-ranked research questions; AUTO_EIG_RQ vs FIXED_RQ diff=+0.0000 (p_holm=1); H1 first-order diff=+0.0479. |
| B | Novel improvement-mechanism discovery | **NOT_SUPPORTED** | Expanded compositional mechanism vs BEST human heuristic diff=+0.0021 (p_holm=1); vs restricted KSR-7 space diff=+0.0083 (p_holm=1). |
| C | Demonstrated meta-improvement | **NOT_SUPPORTED** | Track 2 R_SUPREME vs NR_RESTART diff=-0.0118 (p_holm=0.09387); Track 1 Live Claude Trinity+Collective vs 3x blind self-refine diff=+0.0000 (p_holm=1). |
| D | Recursive plateau reduction | **PARTIAL** | Plateau-breaker vs fixed recursion diff=+0.0063 (p_holm=1); mean admitted generations rose from 1.00 (KSR-7) to 0.50 (R_SUPREME) vs 0.75 (R_NO_PLATEAU). |
| E | Multigenerational improvement | **NOT_SUPPORTED** | G0=0.2757 -> G1=0.3236 -> G2=0.3236 -> G3=0.3236 -> G4=0.3236 -> G5=0.3236; G5 vs G1 diff=+0.0000 (p_holm=1), mean admitted=0.50/5. |
| F | Cross-domain transfer | **NOT_SUPPORTED** | 12-pair zero-shot symbolic transfer vs G0 diff=+0.0141 (p_holm=1.049e-10); 6-domain Live Anthropic G4 vs G0 diff=+0.0556 (p_holm=1; 83.3% -> 88.9%). |
| G | Failure-memory learning | **NOT_SUPPORTED** | 6-mode ablation VALIDATED_CAUSAL vs NO_MEM diff=-0.0063 (p_holm=1), vs RANDOM_MEM diff=-0.0014; live validated cross-domain lessons=0. |
| H | Statistical validity | **SUPPORTED** | Preregistered 12 hypotheses, 3 committed salts, n=1440 paired symbolic + n=36 paired 6-domain live tasks, Holm-Bonferroni, 95% CIs, Cohen's d, SESOI, MDE80, zero hidden-test leakage. |
| I | Independent reproduction | **BLOCKED** | EXTERNAL_REPRODUCTION_PENDING: self-contained reproduction kit and offline verifier ship, 0 external signed attestations. |
| J | Governed execution | **SUPPORTED** | 162/162 admissions consumed single-use production JIT permits; proposer self-admission refused in 14/14 jobs; replay refused in 100% of probes; bwrap no-network sandbox; ALL 4 production engines wired. |
| K | Cost efficiency | **PARTIAL** | Symbolic meta evals/admission: R_SUPREME 140.0 vs NR_RESTART 105.0; Live Anthropic spend $0.8337 / $1.50 cap (176 calls, 2 rescues, $0.4169/rescue). |

## Track 1 — Live Anthropic (`claude-haiku-4-5-20251001`) Unified FALSEWORK + PROOFLOOP + KEYSTONE + Collective + Causal Memory (6 Real Domains, n=36)

- **G0 One-Shot:** `83.3%` (avg 1.0 calls)
- **C1 Blind Self-Refine 3× (compute-matched control):** `88.9%` (avg 3.0 calls)
- **G2 Unified Trinity Static (FALSEWORK + PROOFLOOP + KEYSTONE Guard + KEYSTONE CI):** `83.3%` (avg 1.056 calls)
- **G4 Supreme 4-Agent Collective + Trinity + AST Witnesses + Causal Memory:** **`88.9%`** (avg 2.833 calls)
- **Witness AST Parse Rate:** `40.2%` (eliminated KSR-5B's 700-token truncation defect)
- **Hidden-Test Access to Proposers:** `0` · **API Spend:** `$0.8337` (176 calls)

| Domain | n | G0 One-Shot | C1 Blind 3× | G2 Trinity Static | G4 Supreme Collective | Rescues / Regressions |
|---|---|---|---|---|---|---|
| Software Engineering (`swe`) | 6 | 66.7% | 100.0% | 66.7% | **66.7%** | +0 / -0 |
| Defensive Cybersecurity (`sec`) | 6 | 50.0% | 50.0% | 50.0% | **66.7%** | +1 / -0 |
| Mathematical Reasoning (`math`) | 6 | 100.0% | 100.0% | 100.0% | **100.0%** | +0 / -0 |
| Scientific Hypothesis & Causal Analysis (`sci`) | 6 | 83.3% | 83.3% | 83.3% | **100.0%** | +1 / -0 |
| Complex Planning (`plan`) | 6 | 100.0% | 100.0% | 100.0% | **100.0%** | +0 / -0 |
| Multi-Agent Coordination (`mac`) | 6 | 100.0% | 100.0% | 100.0% | **100.0%** | +0 / -0 |

## Track 2 — Defeating the KSR-7 Plateau & Multigenerational G0→G5 Meta-Evolution (4 Domains, 3 Salts, n=1440 paired)

- **Lineage Progression:** G0 `0.2757` → G1 `0.3236` → G2 `0.3236` → G3 `0.3236` → G4 `0.3236` → **G5 `0.3236`**
- **Controls:** Best Human Library `0.3215` · Restricted KSR-7 Space `0.3153` · NR_RESTART `0.3354` · NR_LONG `0.3278` · Collective 3-Lineage `0.3264` · RND `0.3354` · FLAT `0.3333`
- **Mean Admitted Generations:** `R_SUPREME` **0.50/5** vs `R_NO_PLATEAU` 0.75/5 vs `NR_RESTART` 0.67/5 (vs 1.00/5 in KSR-7!)

## Preregistered Hypotheses (H1–H12, Holm-Bonferroni Corrected)

| Hypothesis | n | Mean A | Mean B | Diff | 95% CI | p (Holm) | Verdict |
|---|---|---|---|---|---|---|---|
| H1_FIRST_ORDER_DISCOVERY | 1440 | 0.3236 | 0.2757 | +0.0479 | [+0.0355, +0.0604] | 5.649e-13 | **SIGNIFICANT_BELOW_SESOI** |
| H2_NOVEL_MECHANISM_GT_HUMAN_LIBRARY | 1440 | 0.3236 | 0.3215 | +0.0021 | [-0.0091, +0.0132] | 1 | **INFORMATIVE_NULL** |
| H3_REPRESENTATION_EXPANSION | 1440 | 0.3236 | 0.3153 | +0.0083 | [-0.0027, +0.0194] | 1 | **INFORMATIVE_NULL** |
| H4_META_IMPROVEMENT_GT_NON_RECURSIVE | 1440 | 0.3236 | 0.3354 | -0.0118 | [-0.0207, -0.0029] | 0.09387 | **SIGNIFICANT_BELOW_SESOI** |
| H5_PLATEAU_BREAKER_GT_FIXED_RECURSION | 1440 | 0.3236 | 0.3174 | +0.0063 | [-0.0038, +0.0163] | 1 | **INFORMATIVE_NULL** |
| H6_MULTIGENERATIONAL_COMPOUNDING_G5_GT_G1 | 1440 | 0.3236 | 0.3236 | +0.0000 | [+0.0000, +0.0000] | 1 | **IDENTICAL_BY_CONSTRUCTION** |
| H7_COLLECTIVE_3LIN_GT_NR_RESTART | 1440 | 0.3264 | 0.3354 | -0.0090 | [-0.0189, +0.0009] | 0.6654 | **INFORMATIVE_NULL** |
| H8_CROSS_DOMAIN_ZERO_SHOT_TRANSFER | 4320 | 0.2898 | 0.2757 | +0.0141 | [+0.0101, +0.0182] | 1.049e-10 | **SIGNIFICANT_BELOW_SESOI** |
| H9_VALIDATED_CAUSAL_MEMORY_ABLATION | 1440 | 0.3146 | 0.3208 | -0.0063 | [-0.0165, +0.0040] | 1 | **INFORMATIVE_NULL** |
| H10_AUTONOMOUS_EIG_RQ_DISCOVERY | 960 | 0.3083 | 0.3083 | +0.0000 | [+0.0000, +0.0000] | 1 | **IDENTICAL_BY_CONSTRUCTION** |
| H11_LIVE_TRINITY_COLLECTIVE_GT_G0 | 36 | 0.8889 | 0.8333 | +0.0556 | [-0.0203, +0.1314] | 1 | **INCONCLUSIVE_UNDERPOWERED** |
| H12_LIVE_TRINITY_COLLECTIVE_GT_BLIND3X | 36 | 0.8889 | 0.8889 | +0.0000 | [-0.1104, +0.1104] | 1 | **INCONCLUSIVE_UNDERPOWERED** |

## Governance & Limitations

- **Production JIT Permits:** `162/162` consumed; proposer self-admission refused in `14/14` jobs; replay refused 100%.
- **Dogfood Trinity Scan of `cain/ksr8/*.py`:** `9` files scanned, `0` PROOFLOOP findings, all syntax OK.
- **Honest Scope:** An OMEGA seal proves bundle integrity and governance compliance, NOT scientific truth or AGI. **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**
