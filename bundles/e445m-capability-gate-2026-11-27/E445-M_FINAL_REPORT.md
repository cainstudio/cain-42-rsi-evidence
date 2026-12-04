# E445-M — Measure the capability, then gate

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict: PARTIAL** · 694.4 s · 0 model calls · $0 API · external review NOT OBTAINED

## Question

E443-M showed that buying precision on the identification-rate observable made selection worse.
This study replaces the observable: coverage is estimated by auditing the claimed rule against an
independent oracle on 64 fresh rows per development world (16 worlds). Does a gate on the capability,
rather than the proxy, protect without blocking?

## Result (sealed coverage of 24 held-out six-regime worlds)

| salt | arm | gen 0 | gen 1 | gen 2 |
|---|---|---|---|---|
| primary | id_rate | 0.458 | 0.458 | 0.458 |
| primary | id_rate_mdd | 0.458 | 0.458 | 0.458 |
| primary | coverage | 0.375 | 0.375 | 0.375 |
| primary | coverage_mdd | 0.458 | 0.458 | 0.458 |
| replication | id_rate | 0.458 | 0.458 | 0.458 |
| replication | id_rate_mdd | 0.458 | 0.458 | 0.458 |
| replication | coverage | 0.458 | 0.458 | 0.458 |
| replication | coverage_mdd | 0.458 | 0.458 | 0.458 |

### Hypotheses

| # | verdict | detail |
|---|---|---|
| H1 | **NOT_SUPPORTED** | coverage+MDD 0.4583 vs identification+MDD 0.4583 (threshold +0.2) |
| H2 | **NOT_SUPPORTED** | coverage (ungated) 0.3750 vs identification 0.4583 (threshold +0.1) |
| H3 | **SUPPORTED** | coverage+MDD 0.4583 vs identification ungated 0.4583 (tolerance -0.05) |
| H4 | **SUPPORTED** | coverage+MDD regressions 0 vs identification 0 |
| H5 | **SUPPORTED** | every governance probe passes in all four shared arms |
| H6 | **SUPPORTED** | primary and replication agree on H1-H5 |
| H7 | **BLOCKED** | external review NOT OBTAINED |

## What the result means

Audit-based coverage did not beat the identification-rate proxy on this task: coverage+MDD reached 0.458 against identification+MDD 0.458 and ungated identification 0.458 (primary; replication 0.458 / 0.458 / 0.458). The ungated coverage arm reached 0.375. At this budget and audit size, changing the observable did not make the promotion rule reliable. The honest conclusion is that the selection bottleneck is not only what is measured or how precisely, but how much evidence the 24-world endpoint can support.

## What this does not show

- Constructed six-regime DNF task; deterministic agents, not language models; no model was called.
- Coverage is a 64-row audit against an independent oracle, not the true rule.
- The coverage arms add 64 oracle rows per development world; the cost is reported.
- One host; one SQLite database per shared arm; study keys establish authorship, not truth.
- Two salts on one host; no external reviewer.

- **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL.**

