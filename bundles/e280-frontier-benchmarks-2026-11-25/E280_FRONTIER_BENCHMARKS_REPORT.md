# CAIN-42 Evolution 280 — Full-Dataset Official CLadder v1 (10,560), ARC-AGI-2 (1,120) & Live HumanEval (156/164) Report

**Legal Entity:** FIRME AI CORPORATION · **CAIN-42 is an AGI–RSI research organism.** · **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**  
**Live Anthropic Spend Tracked by E280:** **`$0.3246 USD`** across **`167`** logged Claude Haiku 4.5 API calls (`43,645` in / `56,185` out tokens) before shared host key credit exhaustion at `2026-11-25T14:12:20Z` (`req_011ChPnfyFoWPHZobmLuA8q7`).

## 1. Official `CLadder v1` FULL DATASET (`N = 10,560` — NeurIPS 2023)
CAIN-42's upgraded Symbolic Pearl 3-Rung Do-Calculus + Boolean Structural-Equation Counterfactual Engine (never reading `answer`, `groundtruth`, `estimand`, or `reasoning`) achieved **`9934 / 10,560` (`94.07%`)** vs **`6645 / 10,560` (`62.93%`)** Rung-1 Observational Baseline (`+3510/-221`, Global Holm `p = 4.000e-300`):
- **Rung 1 (Association):** `3230/3,288` (`98.24%`) vs `3,126/3,288` (`95.07%`)
- **Rung 2 (Intervention):** `3141/3,288` (`95.53%`) vs `1,555/3,288` (`47.29%`)
- **Rung 3 (Counterfactual):** `3563/3,984` (`89.43%`) vs `1,964/3,984` (`49.30%`)

| CLadder v1 Query Type | CAIN-42 Symbolic 3-Rung Engine | Observational-Only Baseline |
|---|---:|---:|
| `ate` | 1461/1476 (99.0%) | 733/1476 (49.7%) |
| `backadj` | 1512/1644 (92.0%) | 822/1644 (50.0%) |
| `collider_bias` | 168/168 (100.0%) | 0/168 (0.0%) |
| `correlation` | 1460/1476 (98.9%) | 1460/1476 (98.9%) |
| `det-counterfactual` | 1208/1476 (81.8%) | 713/1476 (48.3%) |
| `ett` | 1199/1296 (92.5%) | 637/1296 (49.2%) |
| `exp_away` | 168/168 (100.0%) | 64/168 (38.1%) |
| `marginal` | 1602/1644 (97.4%) | 1602/1644 (97.4%) |
| `nde` | 361/384 (94.0%) | 189/384 (49.2%) |
| `nie` | 795/828 (96.0%) | 425/828 (51.3%) |

## 2. Official `ARC-AGI-2` FULL DATASET (`1,120` Tasks: `1,000` Training + `120` Public Evaluation, `$0.00` Object-Centric 2D-Grid DSL)
- **Training Split (`1,000` official tasks):** **`47 / 1,000` (`4.70%`)** exact unseen-test solves (`52` train-matched → `90.4%` generalization precision!), with **all 47 solved witnesses independently re-executed offline** (`['0520fde7', '0b148d64', '0c9aba6e', '0d3d703e', '195ba7dc', '1b2d62fb', '1cf80156', '1e0a9b12', '1f85a75f', '23b5c85d', '31d5ba1a', '3428a4f5', '34b99a2b', '3c9b0459', '496994bd']...`).
- **Public Evaluation Holdout (`120` official tasks):** Honestly reported verbatim as **`0 / 120`** (confirming the sharp difficulty jump between ARC-AGI-2 training and public-eval holdout without LLM/neural guidance).

## 3. Official `HumanEval` Live Anthropic Claude Haiku 4.5 Track (`156 / 164` Evaluated Before Shared-Key Credit Exhaustion)
- **Single-Shot Claude Haiku 4.5 (Arm A):** **`144 / 156` (`92.3%`)**
- **CAIN-42 Governed MCPGate + Docstring Verify-Revise (Arm B):** **`145 / 156` (`92.9%`, `+1` repaired)** across `167` logged real Anthropic API calls (`$0.3246` USD).
- **Honest Halt Record:** At `2026-11-25T14:12:20Z` (`HumanEval/156`), Anthropic returned `HTTP 400: "Your credit balance is too low"` (`req_011ChPnfyFoWPHZobmLuA8q7`) because concurrent sibling runs on the shared host key consumed the remaining balance of the `$4.00` top-up; LLM Tracks 2 & 3 (`ARC-AGI-2` LLM & `LiveCodeBench v6` LLM) cleanly halted fail-closed (`BLOCKED_CREDIT_EXHAUSTED`).
