# E245 — External Benchmark Readiness Matrix & Honest Blocker Registry (Track K, Gate G21)

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Entity:** FIRME AI CORPORATION  
**Official External Benchmark Participation Status:** **BLOCKED (0 official runs claimed)** — CAIN-42 makes ZERO claims of ARC-AGI, SWE-bench, OSWorld, or RSIGym benchmark performance until officially executed under published rules and independently verified.

| Benchmark | Official Rules & Data | Required Hardware / API / Credentials | Estimated Cost | Security & Governance | Current CAIN-42 Status |
|---|---|---|---|---|---|
| **ARC-AGI / ARC-AGI-2** | Public eval + private hidden Kaggle/ARC Prize test harness; grid-to-grid abstraction synthesis | Frontier LLM/VLM API key or multi-GPU neural-program search + official submission account | $50–$500+ API/GPU | Sandboxed code eval inside MCPGate; no internet during hidden test | **BLOCKED** — $0 API budget, no GPU, no official submission credentials |
| **SWE-bench Verified** | Real GitHub repository issue resolution inside per-task Docker evaluation containers | Frontier coding model API + high-disk Docker runner (100+ GB images) + official harness | $100–$1,000+ API | Strict network-egress block & container isolation via MCPGate | **BLOCKED** — $0 API budget & no authorized external model spend |
| **OSWorld / OSWorld 2.0** | Live desktop VM GUI/CLI agent trajectories across Ubuntu apps | KVM/nested virtualization VMs + multimodal VLM API key | $200–$1,500+ API + VM host | Full VM snapshot isolation + MCPGate desktop bridge | **BLOCKED** — no multimodal VLM API budget or dedicated KVM cluster |
| **RSIGym** | Modular EaaS train/infer/rollout/eval/sandbox services for Data/Harness/Joint RSI tracks | Dedicated GPU training cluster + paid frontier LLM API (~$500/benchmark per authors) | $500+/benchmark | Budget-capped permit ledger (already built in E240–E245) | **BLOCKED** — $0 API budget, no GPU, `neural_weight_modification = false` |

## What Is Ready Today (Inside Authorized $0 Scope)
- Permit-ledger budget accounting (`BUDGET_EXHAUSTED` hard stop), default-deny `MCPTransparentInterceptor`, Ed25519 single-use execution receipts, zero-CAIN-import offline verifiers, and 7 internal constructed proxy domains (`algebra`, `graph_rules`, `causal_scm`, `pomdp_plan`, `sequence_dsl`, `bool_circuit`, `grid_ca`).
- Official execution of all 4 external benchmarks remains **BLOCKED** pending explicit owner financial, API, GPU, and account authorization.
