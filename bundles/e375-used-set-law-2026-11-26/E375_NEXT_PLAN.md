# E375 — next plan

1. **Varying used sets.** E375 keeps U fixed. Repeat with a different U per use and measure the check
   cost when the fan-in changes each action (the per-action cost distribution).
2. **Versioned dependencies.** A version counter turns a transient into a detectable event; compare a
   version read (1 integer per use) with reading all k rows.
3. **Noisy used-set reads.** E340–E349 measured per-read noise; repeat with a flaky read of U and a
   majority policy, where the exact check needs k clean reads.
4. **Two-row and regional transients.** A two-row change inside U may be caught by either row; measure
   the union and the cost of a guaranteed check.
5. **Production wiring.** Put the used-set read behind the production MCPGate boundary (E343-G/E344-P/
   E345-R) and measure the tail latency of one k-row read per action.
