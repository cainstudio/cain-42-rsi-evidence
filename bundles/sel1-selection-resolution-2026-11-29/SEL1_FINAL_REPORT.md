# SEL-1 — the selection rule was the bottleneck

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL** · **Verdict: `NOT_SUPPORTED`** · external review NOT OBTAINED · 0 model calls

| salt | FIRST40 | ALL160 | MARGIN | PAIRED | FIXED_TREE2 | FIXED_X2 | ORACLE |
|---|---|---|---|---|---|---|---|
| 8b08df3f | 0.7623 | 0.7706 | 0.7631 | 0.7631 | 0.7004 | 0.7300 | 0.7792 |
| da01074c | 0.7456 | 0.7531 | 0.7542 | 0.7496 | 0.6860 | 0.7181 | 0.7692 |

Sealed depth-3 accuracy (200 fresh clean labels; the three members are fitted once on 80 labels and
every policy chooses among the same fitted models).

## Hypotheses
- **H1_more_validation_helps**: False
- **H2_margin_beats_noise**: False
- **H3_paired_beats_first40**: False
- **H4_headroom_for_better_selection**: False
- **H5_growth_never_hurts**: True
- **H6_x2_right_on_two_group**: False
- **H7_shallow_regression**: True
- **H8_external_review**: BLOCKED

## What the experiment found
1. **Selection is not the bottleneck.** Oracle headroom over the best real policy is only
   **+0.0086 / +0.0150** (pre-registered gate +0.02). A larger sample buys
   **+0.0083 / +0.0075**, and a material-gain margin buys no more. The
   remaining error is the depth-3 XOR ceiling of the learner classes, not the pick.
2. **OEC-2's "growth hurt" did not replicate.** With 36 environments per salt and one shared fit, every
   policy is **+0.0619 / +0.0596** above the two-mechanism control. The
   salt-A harm in OEC-2 was sampling noise in a 24-environment, one-fit design; the sealed OEC-2 numbers
   stand, the *interpretation* is corrected here.
3. **Two-mechanism control did its job.** Without it OEC-2 could not distinguish "the composition is
   bad" from "the pick was unlucky"; with it, composition is safely non-inferior.
4. **The oracle itself is weak.** Even selecting with the clean test labels reaches only
   0.7792 / 0.7692, so no selection rule could have delivered the +0.10 that OEC-1 gated on.

## Limits
Constructed microcosm; the library is given; label costs differ by design; ORACLE is evaluator-only;
two salts on one host; engine withheld. See `SEL1_LIMITATIONS.md`.