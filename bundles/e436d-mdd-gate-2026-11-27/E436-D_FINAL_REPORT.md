# E436-D — The gate is only as good as the signal

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict: MDD_GATE_BLOCKS_GAIN** · 844.6 s · 0 model calls · $0 API · external review NOT OBTAINED

## Question

E424-M showed a portfolio of tied leaders compounds on a six-regime task where one winner cannot.
E423-R's constructive rule was to add a pre-specified minimum detectable difference before promoting.
Does an MDD gate protect the portfolio from noise — or block the real gain because the observable signal is weak?

## Result

| salt | arm | gen 0 | gen 1 | gen 2 |
|---|---|---|---|---|
| primary | winner | 0.458 | 0.458 | 0.458 |
| primary | portfolio | 0.625 | 0.875 | 0.875 |
| primary | portfolio_mdd | 0.625 | 0.625 | 0.625 |
| replication | winner | 0.417 | 0.417 | 0.417 |
| replication | portfolio | 0.625 | 0.833 | 0.917 |
| replication | portfolio_mdd | 0.500 | 0.500 | 0.500 |

### Hypotheses

| # | verdict | detail |
|---|---|---|
| H1 | **NOT_SUPPORTED** | portfolio+MDD final 0.6250 vs portfolio 0.8750 (non-inferiority -0.05) |
| H2 | **NOT_SUPPORTED** | MDD regressions 0 vs portfolio 0 (a regression is a drop >= 0.1) |
| H3 | **SUPPORTED** | portfolio final 0.8750 vs winner 0.4583 (threshold +0.2) |
| H4 | **SUPPORTED** | single winner final 0.4583 <= 0.60 (the task has headroom) |
| H5 | **SUPPORTED** | every governance probe passes in all three shared arms |
| H6 | **SUPPORTED** | primary and replication agree on H1-H5 |
| H7 | **BLOCKED** | external review NOT OBTAINED |

## What the result means

The ungated portfolio compounded **0.625 → 0.875** on the primary salt and **0.625 → 0.917** on replication. The MDD-gated portfolio was **held** from generation 1 onward (0.625 / 0.625 primary, 0.500 / 0.500 replication) because the observable identification rate never improved by the pre-specified 0.10. A single winner stayed at 0.458. **The gate blocked a real gain: an MDD is only as good as the signal it gates on.**

## What this does not show

- Constructed six-regime DNF task; deterministic agents, not language models; no model was called.
- One host; one SQLite database per shared arm; study keys establish authorship, not truth.
- The observable (identification rate) is known to be weak; that weakness is the object of the study.
- The MDD margin 0.10 is pre-specified, not tuned; two salts on one host; no external reviewer.
- **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL.**

