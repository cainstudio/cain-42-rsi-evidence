# E295 — Complete version space against the audit blind spot

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL** · CAIN-42 is an AGI–RSI research organism.

**Verdict: NOT_SUPPORTED** · 6 published false accepts re-run · 24 controls · 0 new labels · 0 model calls · $0 API.

## Question

E293's true audit found 6 wrong claims. Can a verifier over **all consistent 3-term covers** reject them, instead of
sampling more audit rows?

## Result

- All 6 false accepts re-ran exactly (`reproduced: true`).
- In every one, the complete 3-term space contains **one** distinct mask — the wrong claim. The check cannot reject it.
- 23/24 correct controls remain unique; 1 is rejected (liveness cost).
- **0 new labels; 0 false accepts rejected.**

## Why

The false-accept arms are exactly the beyond-threshold arms (`q3_2`, `q5_3`, `q7_4`), where the anchor majority is
corrupted on 20% of rows. The wrong claim is consistent with the corrupted labels, and the true rule is *not* in the
consistent space. This is not a minimality problem; it is **corrupted input**. A verifier over the hypothesis space
cannot recover from wrong labels without an independent source.

## Verdict

**NOT_SUPPORTED**: the complete version space does **not** catch the audit blind spot. It preserves 23/24 correct
claims, but the 6 wrong claims survive. The honest conclusion is that verification must be paired with an independent
label source; completeness of the hypothesis space is not sufficient.

AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL
