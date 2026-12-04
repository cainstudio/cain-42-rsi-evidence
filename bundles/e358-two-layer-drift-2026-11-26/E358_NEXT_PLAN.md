# E358 — next plan

1. **Identify, not only detect.** When the sweep finds a changed row, re-run exact identification on
   the fresh labels and compare the new rule with the certificate's rule; measure the label cost of
   re-identification against the detection latency.
2. **Noisy verifier.** E340–E349 measured pooled audits under independent per-read noise; repeat the
   two-layer defence with a flaky sweep and a re-read policy.
3. **Adaptive sweep.** A public fixed rotation is worst-case optimal for an adversary who knows the
   order but slow on average; a committed hidden permutation lowers the mean. Measure both under a
   rotating salt that is revealed only after each round.
4. **Regional drift.** E350 measured regional blindness; a sweep over rows is not a sweep over
   regions. Test a stratified rotation that guarantees one row from every feature-value half-space
   per cycle.
5. **Production wiring.** Put the certificate check and the sweep behind the production MCPGate
   boundary with per-read permits (E343-G/E345-R), and measure the tail latency of a real round.
