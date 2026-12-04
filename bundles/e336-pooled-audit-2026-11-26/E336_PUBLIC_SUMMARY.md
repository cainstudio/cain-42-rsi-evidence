# E336 — Pooled certificate audits (public summary)

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

A verifier that can see only **how many rows in a group are positive** still catches a wrong
rule at pair resolution: 100.0% of 24 captured
certificates rejected, 0 false accepts, at about half the row
audit's queries (8.96 vs 17.42).

The boundary is real: at group 8 detection falls to 91.7% and at
group 16 to 83.3%; 4 wrong rules
agreed with the aggregate. Pairing rows to balance the claim's prediction did **not** make
aliasing worse, so an auditor cannot provoke a miss deliberately — but a wide aggregate can
still miss.

Verdict **NOT_SUPPORTED**: the preregistered large-group threshold (H4) and the balanced-group
prediction (H5) failed. The useful, replicated result is the **pair frontier** and the measured
aliasing curve.
