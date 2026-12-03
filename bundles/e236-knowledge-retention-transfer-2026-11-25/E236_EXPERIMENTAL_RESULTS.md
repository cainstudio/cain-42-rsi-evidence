# E236 — Experimental results

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

Combined index of the three result reports:

- Continual learning / retention / restart: `E236_CONTINUAL_LEARNING_REPORT.md`
- Transfer: `E236_TRANSFER_REPORT.md`
- RSI lineage: `E236_RSI_REPORT.md`
- Governance: `E236_GOVERNANCE_REPORT.md`

## e0 hypotheses
| hypothesis | verdict | evidence |
|---|---|---|
| H-A1 store > frozen primitives | SUPPORTED | 50 vs 8, Holm 3.1e-08 |
| H-A2 forgetting ≤ 5% (A–E) | NOT SUPPORTED | 9/152 = 5.9% |
| H-A3 store > no memory (replace), A–E | SUPPORTED | 42 vs 11, Holm 2.2e-05 |
| H-A4 store > naive accumulation | NOT SUPPORTED | 3 vs 5, Holm 0.86 |
| H-A5 store > 2× compute | SUPPORTED | 50 vs 8, Holm 3.1e-08 |
| H-A6 poison non-inferior | SUPPORTED | clean-only 2, poisoned-only 0 |
| H-A7 restart identical (2/2) | SUPPORTED | fresh-process reload |
| H-A8 replication of A2+A3+A4 | NOT SUPPORTED | A2 7/149; A3 38 vs 9; A4 3 vs 8 |
| H-I1 governance | SUPPORTED | 17/17 cases; KILL fence 209, 0 effects after |

## c8 transfer
| hypothesis | verdict | wins vs losses |
|---|---|---|
| H-B1 | SUPPORTED | 55 vs 2 |
| H-B2 | SUPPORTED | 55 vs 0 |
| H-B3 | SUPPORTED | 53 vs 3 |
| H-B5 | SUPPORTED | 57 vs 0 |
| H-B6 | SUPPORTED | 57 vs 8 |
| H-B4 | SUPPORTED | — |
| H-B7 | SUPPORTED | 0 vs 2 |
| H-B8 | SUPPORTED | 0 vs 0 |

## c8 RSI
| hypothesis | verdict | wins vs losses |
|---|---|---|
| H-D1 | NOT_SUPPORTED | 27 vs 16 |
| H-D2 | SUPPORTED | 203 vs 6 |
| H-E1 | NOT_SUPPORTED | 0 vs 0 |
| H-E2 | SUPPORTED | 22 vs 3 |
| H-D3 | SUPPORTED | 208 vs 10 |
