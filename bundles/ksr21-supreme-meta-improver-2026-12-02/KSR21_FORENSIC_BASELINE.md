# KSR-21 forensic baseline

Checked 2026-12-02T11:22:07Z · AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED

## KSR-20
- Implementation: `cain/ksr20/` (engine, run, evaluate, stats, api, model_genome).
- **Sealed confirmatory record:** `clawx-site/evidence/ksr20-governed-rsi-2026-12-02/`, **OMEGA-000001636 ALLOWED**, verdict **`DIAGNOSIS_IMPROVER_SUPPORTED_META_SELECTION_NOT`**, 96 worlds, 0 confirmatory model calls, $0.
- The pilot under `artifacts/ksr20` (3 salts × 24 worlds) is preserved and **superseded** by the sealed record.

Sealed headline (KSR-20):
| contrast | Δ capability |
|---|---|
| diagnosis improver − frozen (train) | +0.1992 |
| diagnosis improver − frozen (transfer) | +0.1181 |
| diagnosis improver − compute-matched | +0.1165 |
| diagnosis improver − 2× compute | +0.0191 |
| genome meta-step − diagnosis improver | **−0.0870** |
| recursive (every generation) − once | **−0.0076** |
| causal − shuffled memory | +0.0002 |

**Forensic finding:** KSR-20 establishes a bounded *diagnosis-improver* gain and a **negative meta-selection** result. It does **not** establish recursive improvement; applying the meta-step every generation is not better than applying it once. KSR-21 inherits that sealed negative and changes the improvement procedure itself (failure-conditioned memory, depth-2 invention, causal diagnosis, charged selection), with every selection cost charged.

## KSR-19
Analysis-only and **unsealed**. It narrows KSR-18: ridge fitting alone reproduces the win over raw random, while the engine still beats random+fit 36/12 at equal candidate count (p=3.6e-4). KSR-18's sealed record is unchanged.

## KSR-18
**OMEGA-000001628 ALLOWED.** 48 model-authored held-out tasks; 45W/3L vs linear, 47W/1L vs random AST, 47W/1L vs 2× random AST; 7/7 Holm; $0.125766 API.

## Inherited contracts
1. No result is inherited as a claim; it is inherited as a test.
2. Sealed negatives stay sealed negatives; nothing here rewrites an earlier verdict.
3. KSR-21 makes a narrower claim than KSR-20 attempted.
