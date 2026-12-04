# E156 Final Report — Atlas Replication of E150's Self-Modified Researcher

CAIN-42 · FIRME AI CORPORATION · **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

Preregistration `2e1ea156f572833408b0cdbcf3023307418fea475a3ee19f06cd55fcb4125d55` · 1440 sealed problems · 4320 signed rows.

**E156 INCONCLUSIVE (preregistered rule): on 900 sealed training-family problems, verified discoveries were 10.8% for the self-modified researcher vs 15.8% for frozen G0 (difference -5.0 points, 95% CI -7.0 to -3.0), with 43.1% less research compute.**

Condition (a) of the primary rule (fewer research evaluations) is fixed by the researchers' settings and carries no evidence by itself (docs/E156_INTERPRETATION_NOTE.md, committed before any row existed). The evidence is condition (b): the discovery difference and its interval. A discovery loss smaller than 5 points is not excluded by the rule.

| Family | n | budget D2/G0 | discoveries D2 | discoveries G0 | difference (95% CI) | verdict (descriptive) |
|---|---|---|---|---|---|---|
| bool | 900 | 0.569 | 10.8% | 15.8% | -5.0 (-7.0, -3.0) pts | INCONCLUSIVE |
| bool_F4 | 300 | 0.574 | 2.7% | 7.0% | -4.3 (-7.1, -1.5) pts | INCONCLUSIVE |
| bool_F7 | 90 | 0.578 | 20.0% | 24.4% | -4.4 (-11.3, +2.4) pts | INCONCLUSIVE |
| thr | 150 | 0.574 | 7.3% | 7.3% | +0.0 (-1.9, +1.9) pts | REPLICATED |

Secondary (Holm): S1 `SUPPORTED` (Holm p 0.0283); S2 `SUPPORTED` (Holm p 0.00247); S3 `NOT_SUPPORTED` (Holm p 1); S4 `SUPPORTED` (Holm p 0.0002).

Sealed forecast Brier 0.2394 (0.25 = coin flip). two model calls: the first answer did not parse and the second was sealed (both recorded in forecast.json attempts); the portal session additionally reported one earlier unparsed model call that is not in the file.

## Limits
* Constructed task families; treatments come from E150 (same team).
* Same administrative domain; no external reviewer; external benchmarks BLOCKED.
* Replication of an efficiency result from E150; it does not test more discoveries or recursion.
* The mechanism library is human-designed.
