# KSR-20 — SUPREME RSI EVOLUTION REPORT

**FIRME AI CORPORATION · CAIN-42 · 2026-12-02**

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED · EXTERNAL REPRODUCTION: PENDING**

## Verdict

`DIAGNOSIS_IMPROVER_SUPPORTED_META_SELECTION_NOT`

- **Diagnosis improver vs frozen improver (same 60-evaluation budget):** train
  **0.6063 vs 0.4071** (+0.1992), transfer
  **0.3294 vs 0.2114** (+0.1181).
- **vs compute-matched control:** **0.6063 vs 0.4898** (+0.1165).
- **vs twice-compute control:** **0.6063 vs 0.5872** (179 vs 696 evaluations).
- **KSR-20 meta-selection:** **0.5193**, i.e. **-0.0870** relative to the diagnosis improver. The selector, not the search, is the bottleneck.
- **Recursion and memory:** re-applying meta-selection per generation 0.5117 (no compounding); causal memory 0.6042 vs shuffled 0.6039 (no gain).
- **Hypotheses:** 13/16 supported. Failed: H07, H10, H16.
- **Deterministic, 0 confirmatory model calls. API spent $0.015236 of $6.00.**

## Interpretation

The improver improved — but not because of meta-selection. A **failure-diagnosis**
improver (rank residuals by how many distinct unsolved targets produce them) is a
materially stronger improver than the frozen pair improver at identical cost, on fresh
salts and fresh sealed tasks, and it matches a twice-compute control at ~26% of the
evaluations. The KSR-20 meta-step, which chooses a genome from one-generation development
scoring, mostly chose the old pair genome and lost to the diagnosis genome.

This is **improver improvement without recursive compounding**. It is not evidence of
Level E, of a recursively improving improver, or of general RSI.

## Preserved negatives

- **H07** — SIGNIFICANT_BELOW_SESOI
- **H10** — SIGNIFICANT_BELOW_SESOI
- **H16** — 
- **META_SELECTION_MECHANISM** — The KSR-20 meta-step chose a pair genome in most worlds even though the shared diagnosis genome was better; one-generation development scoring is a noisy selector.
- **RECURSION_DEGRADES** — Applying the meta-step every generation is worse than once.

## Phase 3 status of predecessor experiments (record-level, not re-executed)

| experiment | status | basis |
|---|---|---|
| KSR-19 | COMPLETED | generation ledger + intervention results + cost ledger in `artifacts/ksr19/`; engine 36/12 vs random+fit, 30/18 vs 2x (p=0.056) |
| KSR-18 | COMPLETED (sealed OMEGA-000001628) | KSR-19 reproduced all 48 engine scores exactly |
| E142 open-world discovery | COMPLETED | `artifacts/e142/E142_FINAL_REPORT.md` |
| E143 diagnosis-driven RSI | INCOMPLETE / STALLED | only deployment + prereg pointer present; no sealed result |
| LEX-1 | COMPLETED (sealed record) | `artifacts/lex1/LEX1_SEALED_RUN_REPORT.json` |
| LEX-2 | COMPLETED (report + limitations) | `artifacts/lex2/LEX2_RUN_REPORT.json` |
| RSI-ASCENT / RSI-TWELFTH | COMPLETED records | artifact bundles present; see 15-square registry |

No predecessor was rerun; none of their sealed records was modified.
