# E340 next plan

1. Test a **bounded-error** label oracle (noise concentrated on one side, or correlated within
   a row) rather than independent per-label flips.
2. Cost the audit in **label reads**, not only count queries, and optimize under a joint
   budget; the E340 model says that is the binding quantity under noise.
3. Test **error-correcting repetition**: re-read a group only when its count is ambiguous, and
   measure whether the extra reads buy detection without the proportional noise exposure.
4. Calibrate a tolerance from a pilot noise estimate (t = ceil(2·sqrt(b·eps))) and test whether
   it beats fixed t = 1.
5. Repeat the study on sequential (DFA) certificates, whose labels are longer per row.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
