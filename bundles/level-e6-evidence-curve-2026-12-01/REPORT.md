# LEVEL-E6 — the evidence curve of meta-selection

**Verdict: `NOT_SUPPORTED`** · AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL

Eight policies (thresholds), three meta-budgets (60/120/240), shared dev worlds. The chosen product already matches the
oracle at every budget on both salts: **there was no gap to close**.

| salt | budget | chosen policy | chosen − base (H1) | gap to oracle |
|---|---|---|---|---|
| leve6-alpha | 60 | 0.98 | 0.375 | 0.000 |
| leve6-alpha | 120 | 0.98 | 0.375 | 0.000 |
| leve6-alpha | 240 | 0.98 | 0.375 | 0.000 |
| leve6-beta | 60 | 0.98 | 0.375 | 0.000 |
| leve6-beta | 120 | 0.98 | 0.375 | 0.000 |
| leve6-beta | 240 | 0.98 | 0.375 | 0.000 |

## Hypotheses

| # | claim | result |
|---|---|---|
| H1_underidentified_at_60 | at B=60 the chosen policy trails the oracle by >= 0.10 on H1, both salts | **FAIL** |
| H2_identified_at_240 | at B=240 the gap to the oracle is <= 0.05 on H1, both salts | **PASS** |
| H3_budget_closes_gap | chosen-product improvement rises by >= 0.10 from B=60 to B=240 on H1 | **FAIL** |
| H4_shifted_family | H1-H3 hold on the 30/70 shifted family H2 | **FAIL** |
| H5_replicated | H1-H3 hold on both fresh salts | **FAIL** |

## What this establishes

LEVEL-E3/E4/E5 suggested selection reliability was the wall. E6 shows the wall is not **evidence quantity**:
with eight shared worlds per policy the process already identifies the best product in the declared class. The remaining
gap is the **declared product class itself** — no selector can exceed its oracle. A Level-E effect therefore requires a
richer product space (composition, learned representations), not a bigger budget or a cleverer schedule.
