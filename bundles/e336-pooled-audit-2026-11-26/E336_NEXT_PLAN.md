# E336 next plan

1. Price the privacy/count budget explicitly (queries per accepted claim under a cost model).
2. Test noisy counters (a counter that errs by ±1) — the current auditor is exact.
3. Combine pair aggregation with certificate redundancy (E316/E334): does pooling several
   certificates buy back detection at group 16?
4. Test adaptive grouping that uses observed counts to split aliased groups (binary splitting),
   and measure the query cost of recovering full detection.
5. Re-run on a sequential hypothesis class (E332/E333 DFA certificates) where certificate rows
   are longer and group structure may behave differently.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
