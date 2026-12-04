# E378-S — The fallible second source and the tie

**Verdict: NOT_SUPPORTED_TIE_ESCALATION** · AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL

Exact/24 primary by second-source noise (A has 1% shared):

| policy | B=0% | B=1% | B=5% |
|---|---:|---:|---:|
| SINGLE_A | 15 | 15 | 15 |
| B_ONLY | 24 | 23 | 13 |
| DUAL_NOCHANGE | 24 | 24 | 23 |
| DUAL_ESCALATE_CLEAN | 24 | 24 | 23 |
| DUAL_ESCALATE_FALL | 24 | 24 | 23 |

**Verdict negative as pre-registered: H1, H2, H4 and H5 supported; H3 and H6 failed.** At B=5%, DUAL_NOCHANGE is **23/24** exact with a **0.083** mean false-revocation rate; escalating a tie to a clean third source is also **23/24** and does **not** remove that residual. **The residual is not a tie: the two sources can agree wrong**, so a tie-only escalation cannot see it. A third source must be consulted on agreement too, or the agreement must be audited. The fallible third source (1%) is never worse than no-change but does not repair the residual either. 0 model calls · $0 API.
