# E331 — Next plan

1. **Canonical certificate ordering.** Without a cross-world index, transfer is only
   meaningful for one learner. Define an ordering (e.g. by first-queried row) and re-test.
2. **Per-world re-solve is cheap.** Measure the LP cost against the denial it buys, and
   make "solve every time" the shipped default.
3. **Distribution-shift detection.** Can a verifier tell, from the coverage signature alone,
   that a stored schedule should not be reused? E331's concentration signal is a start.
4. **Pooling that works.** The salt reversal says robust pooling is not the answer; try a
   distributionally robust LP over a distance ball around the target signature.
5. **Integral schedules with per-world re-solve** (extends E327-Q).
6. **Recruit the external reviewer.**
