# E342 next plan

1. Break the inherited aliasing floor: the first read should test a partition that cannot
   alias a near-miss, or a different certificate subset should be used for the fast path.
2. Calibrate the cascade's stopping rule from a pilot noise estimate instead of fixed 3 reads.
3. Price money and latency per read, not only label counts.
4. Test a three-level cascade (read → median → split → row-median) at 10% noise.
5. Repeat on sequential (DFA) certificates, where a group's rows are much more informative.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
