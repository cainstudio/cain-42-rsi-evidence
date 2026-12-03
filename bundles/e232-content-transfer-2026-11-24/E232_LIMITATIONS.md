# E232 limitations

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

- **Designed vocabulary-transfer microcosm.** Source tasks are single 2-op chunks; target shared tasks are three compositions of the same chunks.
- **Shared subset only.** Content transfer is 13/20 on shared tasks and 0/20 on new-concept tasks. No open-world transfer is claimed.
- **Target filter.** Target tasks are selected so the primitive 60,000-candidate depth-8 search cannot solve examples + held-out. This defines a composition-required test, not a natural distribution.
- **No graph or rule-based domain.** Three numeric state spaces and one reverse direction were run; graph and rule-based environments were not built.
- **No external reviewer.** Fresh salts and a same-code reproduction, but no third-party reproduction.
- **Mechanism selection failed.** The source-validation rule promoted a degenerate zero-macro variant; the target was not used for promotion, and the failure is preserved.
- **Chain plateau.** Zero promotions across 5 generations; no recursive improvement claim.
- **Target-dev upper bound was small** (20 tasks) and solved 9/40, below content 13/40; it is not a strong upper bound.
- **Governance:** local read-only compute, 0 model calls, $0; the experiment itself did not execute through MCPGate; publication is OMEGA-sealed. No production changes.
- **Record-level public verification;** engine source withheld; task data and per-task outcomes published.
