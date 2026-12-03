# E240 — Failures, Negative Results, Limitations & Blocked Scope

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

1. **Constructed Multi-Domain Substrate (Not External Benchmarks):** Although E240 expands to 5 genuinely distinct domains (Modular Algebra, Directed Typed Graph Rules, 6-Node Structural Causal Models, Partially Observable Planning, and Sequence DSL), all 5 were constructed in-repo. External third-party benchmarks (SWE-bench, ARC-AGI, OSWorld, RSIGym) are **BLOCKED** under the $0.00 API envelope.
2. **Zero Neural Weight Modification:** `neural_weight_modification = false`. No GPU training or gradient weight updates occurred; all learning is symbolic, causal-SCM, knowledge-graph, and strategy-genome based.
3. **Transfer Scope Limit (G06):** In non-identity structural transfer, aligned macros solved `38/72` shared-concept tasks vs `19/48` target-only new-concept tasks — confirming knowledge transfer accelerates reused concepts rather than inventing novel primitives from scratch.
4. **RSI Saturation & Archive-vs-Greedy Contrast (G09–G10):** Strategy-genome RSI saturates cleanly once beneficial parameter axes are activated; positive sealed generation steps per salt were `[1, 2, 3]`. Archive vs Greedy contrast (`70/144 vs 77/144 (+5/-12, Δ=-0.049, 95% CI [-0.104, +0.007], p=9.75e-01)`) is reported transparently whether statistically separated or tied.
5. **Independent External Review (G17 = PARTIAL):** The standalone offline verifier (`verify_e240_offline.py`) imports zero CAIN code and re-executes witnesses and statistics independently, but was written by the same engineering team. No independent external third-party reviewer has audited E240 (**BLOCKED**).
6. **Hosted Compute Path:** Hosted `cainstudio.online/mcp` was exercised via live read-only preflight (`HTTP [200, 200]`); experiment compute ran locally behind in-process production `MCPTransparentInterceptor` + Ed25519 permits.
7. **Single Host Persistence:** SIGKILL crash-resume and 4-worker lease contention prove process-level and multi-worker durability on one host; host reboot / power-loss and multi-host distributed consensus logs remain future work.
