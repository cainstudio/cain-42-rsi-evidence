# EVD — the evaluation cache is not an independent witness

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: `CACHE_NOT_A_WITNESS_SUPPORTED`.** Eight agents share one governed memory of experiment
results under a **128-label** oracle budget. The cache absorbs duplicate requests, so the colony
observes **128 / 128** distinct rows where a no-cache
colony observes only **95 / 96** on the same budget.

| arm | null FP s1 | null FP s2 | power s1 | power s2 | rows s1 | rows s2 | reported n s1 | n s2 |
|---|---|---|---|---|---|---|---|---|
<tr><td>naive_cache</td><td>0.070</td><td>0.130</td><td>1.000</td><td>1.000</td><td>128.0</td><td>128.0</td><td>1418</td><td>1421</td></tr><tr><td>ess_cache</td><td>0.000</td><td>0.000</td><td>0.465</td><td>0.475</td><td>128.0</td><td>128.0</td><td>128</td><td>128</td></tr><tr><td>naive_nocache</td><td>0.005</td><td>0.015</td><td>0.505</td><td>0.445</td><td>95.0</td><td>96.5</td><td>128</td><td>128</td></tr><tr><td>ess_nocache</td><td>0.000</td><td>0.000</td><td>0.325</td><td>0.295</td><td>95.0</td><td>96.5</td><td>95</td><td>96</td></tr><tr><td>oracle</td><td>0.000</td><td>0.000</td><td>1.000</td><td>1.000</td><td>128.0</td><td>128.0</td><td>128</td><td>128</td></tr>

- **Deduplication is real:** the cache sees **1.35× / 1.33×**
  more distinct rows per label budget, and turns that into **+14.0 / +18.0 points** of power.
- **But a repeated report is not a new observation.** Counting every served request as independent pushes the
  null false-promotion rate to **7.0% / 13.0%** against a 1% target, on a reported
  n of **1418 / 1421** for **128** real rows.
- **The fix is the unit, not the vote:** count distinct rows and the rate returns to
  **0.0% / 0.0%** with the power kept.

**0 model calls**, $0 API, two committed salts, five arms, 4,000 campaigns.

## The law

**The cache is free for the oracle and expensive for the statistics.** The unit of evidence is the
distinct label, not the served request. A governed memory may deduplicate results; it must also
deduplicate the *count of evidence*, or the colony buys confidence it did not earn.

## Limits

Constructed microcosm; a fresh world per campaign; agents are a deterministic 70/30 preference policy,
**not LLM agents**; only within-campaign row-level caching is tested; one promotion rule (99% Wilson);
two salts on one host; **not general RSI**; external reviewer **NOT OBTAINED**.
