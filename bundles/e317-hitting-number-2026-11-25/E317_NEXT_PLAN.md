# E317 — Next plan

1. **Make certificates row-disjoint.** Constrain the learner to unused rows and measure whether
   the 1/k law is recovered; report the label cost of disjointness.
2. **Overlap-aware verification.** Weight the audit probability by each certificate's coverage
   so a shared row cannot deny several certificates at once.
3. **Hitting-set defense.** Add a certificate whose row set is a hitting set for the others,
   or choose certificates to maximize τ.
4. **Price table with overlap.** Recompute E312/E316's forgery and denial prices with the true
   τ and max_cover, and find the cost-optimal mix.
5. **Model-backed certificates.** Test whether a model-backed learner produces more or less
   overlap than the deterministic pinner.
6. **Recruit the external reviewer.**
