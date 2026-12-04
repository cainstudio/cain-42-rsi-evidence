# E338 next plan

1. Test a **noisy** count oracle (a counter that errs by ±1) — both repetition and the
   independence model are untested under a fallible verifier.
2. Choose the group size from the certificate size (e.g. b ≈ |X|/2 or |X|/3) and test whether
   that removes the systematic-aliasing floor observed at group 16.
3. Price real privacy budgets: one count query per group, with a per-query cost and a budget.
4. Combine repetition with certificate redundancy (E316/E334) — does repeating partitions over
   several certificates beat repeating over one?
5. Test the same repetition law on sequential (DFA) certificates (E332/E333), where the
   certificate rows are much longer.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
