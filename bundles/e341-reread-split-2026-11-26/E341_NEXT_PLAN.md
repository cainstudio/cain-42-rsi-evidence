# E341 next plan

1. Bound the counter's error instead of assuming a rate: a one-sided or correlated error model
   changes what a median can outvote.
2. Tune the split policy: audit a flagged group's rows with a row-level majority instead of a
   single read, and price the extra reads.
3. Choose the group size and the re-read count jointly from a pilot noise estimate.
4. Test whether a two-level policy (re-read, then split only if the re-read disagrees) dominates
   either policy alone.
5. Repeat on sequential (DFA) certificates, where the certificate is much longer than a group.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
