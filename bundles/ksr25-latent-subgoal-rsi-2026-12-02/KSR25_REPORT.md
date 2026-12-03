# CAIN-42 KSR-25 — Latent-Subgoal RSI

**Status:** `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED`

**Record:** FROZEN CONFIRMATORY RECORD — PENDING OMEGA SEAL
**Freeze SHA-256:** `b122cccf82bc34bc1d06a25a308eafa5f08dbb963da0c51601ec700ba4c83898`

## Track 1 (128 worlds = 2 salts x 64)

| Arm | Primary | Depth-2 | Depth-3 | Transfer | Useful evals | Cap/1k useful | Bridges |
|---|---:|---:|---:|---:|---:|---:|---:|
| `FROZEN` | 0.2001 | 0.3032 | 0.0969 | 0.1924 | 1119 | 0.1787 | 0 |
| `FROZEN_2X` | 0.2708 | 0.3699 | 0.1716 | 0.2439 | 2239 | 0.1209 | 0 |
| `RESERVE` | 0.1818 | 0.2913 | 0.0723 | 0.1787 | 1120 | 0.1623 | 0 |
| `SG` | 0.3956 | 0.4556 | 0.3357 | 0.3274 | 1116 | 0.3545 | 20 |
| `SG_RANDOM` | 0.0992 | 0.1772 | 0.0212 | 0.1099 | 1116 | 0.0889 | 20 |
| `SG_2X` | 0.4254 | 0.4878 | 0.3630 | 0.3633 | 2236 | 0.1903 | 20 |

## Hypotheses

| ID | Hypothesis | Delta | 95% CI | MDE80 | p (Holm) | Verdict |
|---|---|---:|---|---:|---:|---|
| `H01` | SUBGOAL_BEATS_FROZEN_ON_DEPTH3 | +0.2388 | [+0.2079, +0.2697] | 0.0438 | 0 | **CONFIRMED_DECISION_GRADE** |
| `H02` | SUBGOAL_BEATS_FROZEN_ON_PRIMARY | +0.1956 | [+0.1746, +0.2165] | 0.0296 | 0 | **CONFIRMED_DECISION_GRADE** |
| `H03` | MINED_BRIDGES_BEAT_RANDOM_BRIDGES | +0.2634 | [+0.2357, +0.2912] | 0.0393 | 0 | **CONFIRMED_DECISION_GRADE** |
| `H04` | SUBGOAL_BEATS_2X_NO_SUBGOAL_ON_DEPTH3 | +0.1641 | [+0.1300, +0.1981] | 0.0482 | 1.11e-16 | **CONFIRMED_DECISION_GRADE** |
| `H05` | SUBGOAL_TRANSFERS_ZERO_SHOT | +0.1350 | [+0.1129, +0.1571] | 0.0313 | 0 | **CONFIRMED_DECISION_GRADE** |
| `H06` | SUBGOAL_CAPABILITY_PER_USEFUL_EVAL | +0.2336 | [+0.2178, +0.2494] | 0.0223 | 0 | **CONFIRMED_DECISION_GRADE** |
| `H07` | DEPTH2_RETENTION_NON_INFERIOR | +0.1523 | [+0.1306, +0.1741] | 0.0308 | 0 | **CONFIRMED_NONINFERIOR** |

## Integrity gates

| Gate | Passed | Detail |
|---|---|---|
| `H08_EXACT_CHARGED_PARITY` | PASS | 768 rows; 1x=1120, 2x=2240 |
| `H09_ZERO_LABEL_AST_AUDIT` | PASS | regime reads=0, depth_class reads=0 |
| `H10_SUBGOAL_LEAKAGE_GUARD` | PASS | sealed hash -> ValueError(LEAKAGE_GUARD) |
| `H12_OFFLINE_VERIFIER_CLEAN` | PASS | 834/834 checks pass |
| `H12_LIVE_MODEL_TRACK` | FAIL | NOT_RUN: frozen api_hard_cap_usd=0.00; Track 2 deferred until Track 1 is decision-grade |
| `H11_OFFLINE_VERIFIER_AND_TAMPER` | PASS | clean=True, tamper 12/12 rejected |

Tamper: **12/12 rejected**. External reproductions: **0**. API spend: **$0.00**.

Limitations: constructed permutation substrate; one host; deterministic agents (not LLM); the suffix vocabulary, support rule and reserve size are operator-declared; dev labels only for mining; no external reviewer; no third-party audit.

`AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED`.
Entity: FIRME AI CORPORATION. Team: Vincent Noriega (founder) and his two co-founders.
