# E306 — Next plan

1. **Confirm the safety result with a fresh salt and a larger label budget** (130-150) so the
   liveness clause is not the confound; keep the certificate mechanism unchanged.
2. **Make the corruption sparse enough for random sampling to miss.** This requires a wrong rule
   whose disagreement set is small; in this grammar a one-literal decoy disagrees on a large
   block, which is why random auditing was also sound. Test a restricted grammar or a rule class
   with local edits.
3. **Attack the certificate itself**: a colluder that lies only on the certificate rows after
   observing them (an adaptive audit target), and a certificate that is valid but not minimal.
4. **Replace the truthful auditor with a second fallible panel** (E302/E305 direction) and ask
   what quorum over the certificate rows is required.
5. **Measure the trust footprint across grammar depth** (3/4/5 terms) and against the E298-P
   fail-closed cases.
6. **Recruit the external reviewer.**
