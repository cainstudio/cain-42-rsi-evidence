# E243 — Failures, Null/Inconclusive Results, Limitations & Blocked Scope

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

1. **Constructed Internal Domains Only (External Benchmarks BLOCKED):** Although E243 expands to 6 distinct domains (adding Boolean Circuit Logic `bool_circuit`) and adds 12% noise, 2 hidden confounders, and 15% misspecification, all domains remain internal constructed proxies. Official external benchmarks (ARC-AGI, SWE-bench, OSWorld, RSIGym) are **BLOCKED** ($0.00 envelope / no credentials).
2. **Zero Neural Weight Modification:** `neural_weight_modification = false`. No GPU training or gradient updates were performed.
3. **Independent External Reviewer BLOCKED (G17 = PARTIAL):** `verify_e243_offline.py` imports zero CAIN code and independently re-executes witnesses & statistics, but was authored by the same engineering team. No third-party external auditor has reviewed E243.
4. **Honest Reporting of Any Non-Supported / Partial Hypotheses:**
   - Hypotheses supported: `7/9`
   - Any hypothesis marked `PARTIAL` or `NOT_SUPPORTED` (`['H05_causal_intervention_superiority', 'H06_recursive_research_improvement']`) is preserved verbatim in `E243_RUN_REPORT.json` and `E243_ACCEPTANCE_REGISTRY.json` without post-hoc threshold edits.
5. **Hosted Compute Scope:** Hosted `cainstudio.online/mcp` was exercised via live read-only preflight; experiment compute ran locally behind in-process production `MCPTransparentInterceptor` + Ed25519 permits.
