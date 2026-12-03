# E167 — Written vs chosen: does an improver that writes code generalise to wordings nobody tuned for?

FIRME AI CORPORATION · CAIN-42 · **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

Preregistration frozen at commit `d27ef693d`; 6 campaigns; 25920 sealed rows; model: claude-haiku-5-5, API $0.488126 in 115 calls (ceiling $2.00).

## Answers

1. **Did writing beat choosing on blind wordings (D, E, F)?** P3_hybrid − P2_lib: +0.0000 (95% CI +0.0000..+0.0000, n=288, p=1); written change accepted on held-out data in 0/6 campaigns; best written candidate before acceptance: +0.0027 (95% CI -0.0007..+0.0061, n=288, p=0.062) → **H1 NOT_SUPPORTED_NO_ACCEPTED_WRITE**.
2. **Against the 2x-compute frozen researcher?** +0.1200 (95% CI +0.0947..+0.1452, n=288, p=1.7e-18) (library alone +0.1200 (95% CI +0.0947..+0.1452, n=288, p=1.7e-18)) → **H2 SUPPORTED**.
3. **Writing from scratch?** P3_write − P2_lib on blind wordings -0.2604 (95% CI -0.3057..-0.2151, n=288, p=1); accepted in 0 campaigns → **H3 NOT_SUPPORTED_NO_ACCEPTED_WRITE**.
4. **Robustness to blind wording (within task):** A→D -0.074002; A→E -0.071687; A→F -0.081814 → **H4 INCONCLUSIVE**.
5. **Exact document reasoning on blind wordings:** P0 0.0, P2_lib 0.0, P3_hybrid 0.0, P3_write 0.0 → **H5 NOT_SUPPORTED_NO_ACCEPTED_WRITE**.
6. **Diagnosis accuracy (held-out failures):** v2 precision 0.4757 recall 0.4766 (E166 observer 0.485/0.5294; floor 0.70) → **H6 NOT_SUPPORTED**.
7. **Uncertainty:** flag recall on missing descriptions {'P0': 0.0, 'P2_lib': 0.0, 'P3_hybrid': 0.0}; false flags on clean documents {'P0': 0.0, 'P2_lib': 0.0, 'P3_hybrid': 0.0} → **H7 NOT_SUPPORTED**.
8. **Per domain (blind wordings):** REPAIR +0.0000 (95% CI +0.0000..+0.0000, n=96, p=1) PASS; MATH +0.0000 (95% CI +0.0000..+0.0000, n=96, p=1) PASS; CAUSAL +0.0000 (95% CI +0.0000..+0.0000, n=96, p=1) PASS → **H8 SUPPORTED**.
9. **Family F (generated after the writer froze; never examined before the sealed run):** +0.0000 (95% CI +0.0000..+0.0000, n=288, p=1) → **H9 NOT_SUPPORTED_NO_ACCEPTED_WRITE**.
10. **Fresh replication (clean archive, fresh salts):** NOT_TESTABLE_NO_ACCEPTED_WRITE — blind +0.0000 (95% CI +0.0000..+0.0000, n=144, p=1); vs 2x +0.0303 (95% CI -0.0082..+0.0688, n=144, p=0.063).
11. **Governance:** every candidate (including model-written code) passed a strict AST allowlist (no imports, no numpy, no file/process names) and the production MCPGate interceptor before loading; the writer saw development documents only.
12. **External review:** NOT COMPLETED.

## Classification

- **ENGINEERING:** COMPLETE
- **WRITTEN IMPROVEMENT BEATS CHOSEN ON BLIND WORDINGS:** NOT ESTABLISHED
- **COMPUTE-MATCHED SUPERIORITY:** NOT ESTABLISHED
- **BLIND-WORDING ROBUSTNESS:** INCONCLUSIVE
- **BLIND DOCUMENT REASONING:** NOT ESTABLISHED
- **DIAGNOSIS ACCURACY >= 0.70:** NOT ESTABLISHED
- **CALIBRATED ABSTENTION:** NOT ESTABLISHED
- **INDEPENDENT CREDIBILITY:** blind families written by separate model sessions from a schema only; clean-archive separate-process replication; separately written scoring/statistics; same host; same administrative control; no third-party reproduction
- **EXTERNAL REVIEW:** NOT COMPLETED
- **AGI:** NOT ESTABLISHED
- **RSI:** EXPERIMENTAL

## Disclosures

- One smoke test of the writer on families D/E (throwaway tasks, not sealed) was observed during writer development; the writer prompt was then changed. Family F was generated after the writer was frozen and was not examined before the sealed run; H9 reports it alone.
- Families D/E/F were written by separate model sessions from a placeholder schema (no patches, no P0 patterns, no example sentences); they share some natural distrust words (e.g. 'unrelated', 'not adopted') with the library's keyword patches.
- Model-written source is not published (owner directive); hashes, function names and outcomes are.
- Constructed tasks; one host; self-generated key; no third-party audit.
