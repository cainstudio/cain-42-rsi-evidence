# E331 — next plan

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

1. **Lease-bounded acceptance.** Bind every accepted rule to a fresh-row re-verification
   before each use, and measure the cost of the lease against the transient-wrong-claim
   window (E331 measured 59 transient wrong claims).
2. **A better change point.** E331 localised the drift only to the first conflict row
   (median 11 labels late). Test a licensed change-point estimate that
   uses the pre-drift rule R0 and the guarantee that every pre-drift label fits R0, without
   ever including a pre-drift row in the new identification.
3. **A drift with an unobserved effect.** Construct a drift whose difference is concentrated
   on rows the active policy avoids, and measure how long a stale rule survives.
4. **Multiple drifts.** More than one change in a run; does repeated suffix recovery compound
   or degrade?
5. **A fallible oracle under drift.** Combine E281/E296 (Byzantine labels) with a moving rule:
   the hardest case in this line, and the closest to a real deployment.
6. **External review.** The blocker is unchanged: the owner's rule forbids RSI promotion
   beyond EXPERIMENTAL without an outside reviewer.
