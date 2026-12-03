# E294 — Final report: correlated cross-checks

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Question
E292's 10-row second-panel cross-check removed false accepts. Does it still work when the two panels' failures are **correlated** (50% or 100% shared lie set), and does an outside 40-row audit restore safety?

## Design
- 8-feature, 3-term × 3-literal exact-length DNF; 24 worlds × 2 salts; 4 configurations; active and random = **384 cells**.
- Panel A has two colluders; panel B is honest, independently colluded, 50% correlated, or 100% correlated.
- Arms: `cross10`, `cross40`, `cross10_audit40` (outside oracle E, 40 rows).
- 0 model calls, $0 API.

## Results (active)

| Configuration | cross10 false | cross10_audit40 false |
|---|---|---|
| honest / honest | 0 | 0 |
| independent colluders | 0 | 0 |
| 50% correlated | 0 | 0 |
| 100% correlated | **0** | **0** |

Cross10 and the outside audit both produced **0 false accepts in 384 cells**. Cost of adding the audit: **1.062×** (163.6 vs 154.1 labels).

## Hypotheses

| Hypothesis | Verdict | Evidence |
|---|---|---|
| H1 corr100 cross10 false ≥1 | **NOT_SUPPORTED** | 0 — the predicted correlation failure did not occur |
| H2 audit restores zero false | **SUPPORTED** | 0/384 for both arms |
| H3 honest baseline ≥20 | **SUPPORTED** | 23/24 |
| H4 correlation risk | **SUPPORTED (trivially)** | 0 ≥ 0; this is not evidence of a risk |
| H5 cost ≤2.5× | **SUPPORTED** | 1.062× |
| H6 replication | **NOT_SUPPORTED** | 0 on replication |
| H7 external reviewer | **BLOCKED** | NOT OBTAINED |

## Verdict: **PARTIAL**

The predicted **correlation-induced false accept did not appear** on this salt. The cross-check and the outside audit were both safe; the audit added only 6.2% labels. The honest conclusion is not "correlation is safe": it is that this run did not expose the failure mode, and H1/H6 were wrong. The result is a **negative hypothesis**, published as such.

## Limits
- Constructed DNF; same team wrote worlds and verifier.
- Correlation is a shared hash-selected row set, not a physical common cause.
- Two colluders per panel, not an optimal adversary.
- Absence of false accepts is not proof of independence.
- No external reviewer; no third-party audit.
