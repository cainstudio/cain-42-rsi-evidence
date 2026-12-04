# E443-M — Buy the measurement, then gate

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict: NOT_SUPPORTED** · 952.0 s · 0 model calls · $0 API · external review NOT OBTAINED

## Question

E436-D showed that an MDD gate blocked a real portfolio gain because the observable was weak.
This study buys a stronger estimate of the **same** observable (24 development worlds instead of 8)
and asks whether the gate then protects without blocking. The strong arms cost 3× the development
episodes; the cost is reported, not equalised.

## Result (sealed coverage of 24 held-out six-regime worlds)

| salt | arm | gen 0 | gen 1 | gen 2 |
|---|---|---|---|---|
| primary | portfolio | 0.625 | 0.792 | 0.958 |
| primary | portfolio_mdd | 0.625 | 0.625 | 0.625 |
| primary | portfolio_strong | 0.500 | 0.500 | 0.500 |
| primary | portfolio_mdd_strong | 0.500 | 0.500 | 0.500 |
| replication | portfolio | 0.625 | 0.750 | 0.917 |
| replication | portfolio_mdd | 0.667 | 0.667 | 0.667 |
| replication | portfolio_strong | 0.375 | 0.292 | 0.292 |
| replication | portfolio_mdd_strong | 0.375 | 0.375 | 0.375 |

### Hypotheses

| # | verdict | detail |
|---|---|---|
| H1 | **NOT_SUPPORTED** | strong+MDD final 0.5000 vs weak+MDD 0.6250 (threshold +0.1) |
| H2 | **NOT_SUPPORTED** | strong+MDD final 0.5000 vs ungated weak portfolio 0.9583 (tolerance -0.05) |
| H3 | **NOT_SUPPORTED** | strong portfolio final 0.5000 vs weak portfolio 0.9583 (>=) |
| H4 | **SUPPORTED** | strong+MDD regressions 0 vs weak portfolio 0 |
| H5 | **SUPPORTED** | every governance probe passes in all four shared arms |
| H6 | **SUPPORTED** | primary and replication agree on H1-H5 |
| H7 | **BLOCKED** | external review NOT OBTAINED |

## What the result means

Buying a stronger estimate of the same observable did not fix the gate: the strong+MDD arm reached 0.500 against the weak+MDD arm's 0.625 and the ungated weak portfolio's 0.958 (primary; replication 0.375 / 0.667 / 0.917). The strong **ungated** arm also fell to 0.500: more measurement of the same quantity changed which leaders were kept and made the portfolio worse. **The problem was never precision; it was validity.** A margin, and a stronger estimate, only help when the observable measures the capability being promoted.

## What this does not show

- Constructed six-regime DNF task; deterministic agents, not language models; no model was called.
- The strong arms cost 3× the development episodes; this is a precision purchase, not a free gain.
- One host; one SQLite database per shared arm; study keys establish authorship, not truth.
- Two salts on one host; no external reviewer.
- **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL.**

