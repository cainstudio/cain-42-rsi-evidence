# E364 — next plan

1. **Two-row and regional timing.** E354/E350 covered two-row and regional drift for a pre-placed
   change; repeat the timing analysis for a two-row injection (the adversary times the later row) and
   for a regional fault (every row of one feature-value half-space).
2. **Cost as the only lever.** E364 shows secrecy does not shorten the timing bound. Measure the cost
   frontier directly: S in {8, 16, 32, 64, 128} under a timing adversary, and whether an adaptive S
   (larger after an alarm) beats a fixed S at equal expected cost.
3. **Noisy verifier.** E340–E349 measured pooled audits under per-read noise; repeat the timing law
   with a flaky sweep and a re-read policy, where the adversary may also target reads it expects to fail.
4. **Recovery interaction.** E361-R recovered after an alarm and E363-L made recovery a lease; combine
   the fixed-cycle sweep with a lease whose check order is itself a fixed cycle, and measure wrong uses
   under a timing adversary.
5. **Production wiring.** Put the fixed-cycle sweep behind the production MCPGate boundary with
   single-use per-read permits (E343-G/E345-R/E345-R) and measure the tail latency of a real round on a
   deployed host.
