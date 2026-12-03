# E245 — Failures, Inconclusive Results, Limitations & Blocked Scope

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

1. **Internal Constructed 7-Domain Substrate Only:** External benchmarks (`ARC-AGI`, `SWE-bench`, `OSWorld`, `RSIGym`) are **BLOCKED** ($0.00 API envelope / no credentials).
2. **Zero Neural Weight Modification:** `neural_weight_modification = false`.
3. **External Third-Party Audit BLOCKED (G19 = PARTIAL):** `verify_e245_offline.py` and `E245_EXTERNAL_AUDIT_PACKAGE.md` are published with zero CAIN imports, but no external independent human auditor has executed them yet.
4. **Non-Supported / Partial Hypotheses Preserved Verbatim:** `['H01_champion_ast_rsi', 'H05_causal_world_model_complete']`.
5. **Hosted Compute Scope:** Hosted `cainstudio.online/mcp` verified via live read-only preflight; experiment compute ran locally behind production `MCPTransparentInterceptor`.
