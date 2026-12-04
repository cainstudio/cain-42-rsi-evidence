# E281 next research plan

1. **Collusion detection without an outside oracle.** E281 shows a 2-of-3 quorum cannot outvote two colluders.
   Next: give the oracles independent provenance (separate identities and challenge histories) and test whether
   cross-oracle consistency on *disjoint* audit rows can detect the pair before any rule is claimed.
2. **Adaptive adversary.** Replace the random/hash liar with an adversary that observes the learner's surviving
   covers and flips the single most informative label; measure the label cost of preserving exactness.
3. **Audit economics.** Calibrate audit size against claim risk: what is the smallest audit that keeps false accepts
   at zero for a given liar rate and hypothesis class?
4. **Label noise that is not adversarial.** Test independent random noise (not a fixed liar) and compare majority,
   repetition and error-tolerant covers at equal query cost.
5. **Scale.** Repeat the quorum study at 9 features and 4 terms (the E273 regime) and confirm the label advantage
   survives the larger structure.

AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL
