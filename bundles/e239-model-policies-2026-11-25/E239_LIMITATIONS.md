# E239 — Limitations

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

- Constructed E201 string families; no natural-language, scientific or software benchmark.
- One model (`claude-haiku-5-5`), one effort setting, one run; 64 proposals is a small sample.
- The policy space is human-designed; the model selects inside it and does not write the engine.
- The sealed tasks are program-disjoint but from the same generators; the **ceiling at 67/144** is a property of the domain and solver depth.
- The primary hypotheses compare pooled solved counts; with no discordant pairs McNemar cannot support them. Ties are reported, not broken.
- The model's forecasts scored on only 15 of 36 pairs (the rest tied); the Brier interval is correspondingly narrow.
- The critic ranking is secondary and based on 9 items.
- API cost is an estimate from token counts at published list prices, not provider billing.
- Same team wrote engine, controls and verifier; no external reviewer; engine source withheld from the public bundle.
