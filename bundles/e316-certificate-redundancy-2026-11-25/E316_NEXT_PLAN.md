# E316 — Next plan

1. **Disjoint certificates.** Build k certificates on disjoint row sets and measure whether
   independence (not just query order) changes the denial and forgery prices.
2. **Mixed policies.** Audit one certificate fully and spot-check the others; find the cheapest
   policy that keeps both prices above a threshold.
3. **Adaptive redundancy.** Choose k from the attack surface rather than a fixed 4.
4. **Price table under cost.** Put a price on labels and audit rows and compute the defender's
   cost-optimal mix of audit quorum and redundancy.
5. **Model-backed certificates.** Replace the deterministic learner with a model-backed
   identifier and test whether certificate contamination changes.
6. **Recruit the external reviewer.**
