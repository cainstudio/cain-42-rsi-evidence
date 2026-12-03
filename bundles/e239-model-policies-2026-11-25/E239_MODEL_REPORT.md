# E239 — Model report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

| Role | Calls (settled) | Output | Result |
|---|---|---|---|
| proposer | 16 OK (plus failed schema attempts at $0) | 64 policies | 64/64 valid; best proposal = default policy |
| forecaster | 4 attempts, 1 OK | 36 pairwise probabilities | Brier **0.1837** (95% CI [0.166, 0.2016666666666667]), 15 non-tie pairs |
| critic | 3 attempts, 2 OK | ranking of 9 finalists | rho **0.639**, permutation p **0.0415** |

- Model: `claude-haiku-5-5` via the E154 client; hard cap **$5.60**; **$0.008071** spent; **47** settled calls.
- Failed API 400 attempts cost **$0.00**; they were caused by unsupported JSON-schema keywords (`maxItems`, `minimum`, `maximum`) and are recorded in the ledger and raw log.
- The model never saw a sealed task or a sealed result. All outputs were hashed before the first sealed task.
- The model is data, never authority: a policy runs only if the deterministic runner accepts it.
