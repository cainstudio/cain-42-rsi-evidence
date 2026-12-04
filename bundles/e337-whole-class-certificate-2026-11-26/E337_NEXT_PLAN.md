# E337 — Next plan

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

E337 makes the class explicit and shows that a greedy class certificate is sound at
8.0 rows. It leaves open:

1. **A tractable exact minimum.** The ILP did not close in the time box; the minimum is a hitting
   set over 57k difference sets and needs a specialised exact solver (constraint generation with a
   certified lower bound, or symmetry-aware B&B).
2. **A held-out class.** Soundness here is relative to ≤4 states. Measure how many 5- and 6-state
   machines agree on every row; the scope boundary is a number, not an assumption.
3. **A cross-class certificate.** Two interacting machines (a product), where a local class
   certificate for each component may not pin the global behaviour.
4. **A verifier with noisy labels.** The anchor here is exact; E340 measured what noise does to a
   count audit. Combine the class certificate with a noisy oracle and measure the class-level
   false-accept rate.
5. **A deployment verifier** and an external reviewer. Neither exists.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
