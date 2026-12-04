# E311 — Next plan

1. **Strategic subset selection.** Let the adversary choose S to cover the certificate (the E310
   targeted case) and measure the minimum overlap that guarantees denial.
2. **Correlated audit majority.** Three panels with pairwise correlation: map the exact boundary
   between the (1,0,0) safe cell and the (1,1,0) failure.
3. **Verifier diversity.** Combine panels of different model families or different label sources;
   measure whether diversity lowers the effective overlap.
4. **Budgeted verification.** Combine the E307 anchor-rate budget with the E311 curve: what is the
   cheapest audit policy whose forgery risk stays below a threshold?
5. **Certificate re-issue after denial.** Measure whether a fresh certificate on disjoint rows can
   restore liveness against a static (not adaptive) liar.
6. **Recruit the external reviewer.**
