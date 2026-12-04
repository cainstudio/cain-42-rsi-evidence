# E372-T — next plan

1. **Per-action dependencies.** E372-T uses one shared row per mission. Repeat with a distinct row per
   action and measure the boundary check's cost at the per-action granularity (1 row/action).
2. **Logged state.** A transient is invisible to sampling but visible to an append-only log or a
   version counter. Measure a versioned dependency (read the version, not the rows) against the same
   adversary: does it turn the sampling problem into a detection problem?
3. **Noisy boundary.** E340–E349 measured audits under per-read noise; repeat the boundary check with a
   flaky dependency read and a re-read policy.
4. **Two-row transients.** E350/E354 covered regional and two-row persistent drift; a two-row transient
   may be caught by either row's check — measure the union.
5. **Production wiring.** Put the boundary check behind the production MCPGate boundary (E343-G/
   E344-P/E345-R) and measure the tail latency of one dependency read per action.
