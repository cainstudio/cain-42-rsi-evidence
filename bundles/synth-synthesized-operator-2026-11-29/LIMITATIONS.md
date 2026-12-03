# SYNTH-1 — limitations (do not override)

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL** · external review: NOT OBTAINED · independent reproductions: 0

1. **Constructed boolean families.** D3/D5 are designed so that a 4-/5-bit component lies outside the
   declared library (`TREE2` is 2-bit, `TT3` is 3-bit, `WALSH` is parity, `LINEAR` is a threshold). The
   effect is a property of that design.
2. **The operator genome and its fragments are operator-declared.** The organism selects, composes and
   verifies them; it does not invent an arbitrary program language.
3. **The sealed split is never read inside any operator**, but the same team wrote the generators and the
   evaluator. There is no external reviewer.
4. **One host, deterministic, 0 model calls, no neural weights.** Nothing here is a language model.
5. **`EQUAL` is the strongest control.** Where it matches or beats the synthesised operator, the honest
   conclusion is that *depth plus validation selection*, not the synthesised table, carries the gain.
6. **The compounding arm is a warm start.** Inheriting the generation-1 operator saves operator-search
   budget; it is not evidence of open-ended compounding.
7. **DNF2 is a measured regression.** Peeling is the wrong composition for an OR-of-conjunctions target;
   the study reports it rather than hiding it.
