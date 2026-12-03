# E242 — Limitations

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

- Constructed E201 string families; no natural-language or scientific benchmark.
- One model (`claude-haiku-5-5`), one effort setting, one run; 32 selectors is a small sample.
- The selector chooses macros from solved development programs; it does not write the learner, the tasks or the evaluator.
- Sealed tasks are program-disjoint but from the same generators.
- The strongest control is a primitive search at depth 6 / 60,000 candidates; a win only by spending more is not a selector improvement.
- Selector code is withheld; the verifier re-applies published witnesses, it does not re-run the selector or the search.
- Same team wrote engine, controls and verifier; no external reviewer.
- API cost is an estimate from token counts at published list prices, not provider billing.
