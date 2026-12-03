# E287 next research plan

1. **Verification strength is the binding constraint.** E286 (a concurrent session) varies audit size on the E281
   learner; E287's single-world failure is the same phenomenon under adaptive collusion. The next step is an audit
   whose size is derived from the observed cover disagreement, not fixed at 40.
2. **Adversarial audit selection.** Choose audit rows on which the surviving covers disagree, so a near-miss rule
   cannot agree with truth on the sample. Test whether 20 targeted rows beat 200 random ones.
3. **Anchor independence.** Model anchors with correlated failures (shared provenance) and measure how many
   independent roots are needed before the quorum guarantee holds.
4. **Subtler collusion.** Let the pair lie only on rows where a single lie would change the active choice, with a
   limited lie budget, instead of tying entire phases.
5. **Formal bound.** Derive the audit size needed to keep the false-accept probability below a target for this
   hypothesis class, and test the bound empirically.

AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL
