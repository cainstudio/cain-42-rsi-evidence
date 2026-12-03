# P-6 - does the selection fix survive a second substrate? (OMEGA seal pending)

**Verdict: SELECTION_METHOD_DOES_NOT_TRANSFER** . AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL . 0 model calls . external review NOT OBTAINED.
**Floor effect: True** - this is the finding, not a footnote.

| substrate | UNPAIRED | PAIRED |
|---|---|---|
| boolean 2-term DNF (7 bits) | +0.167 | +0.667 |
| words over 6 unary maps on Z/61 | +0.000 | +0.000 |

The boolean direction replicates P-5 (paired better). On the integer substrate **both arms solved zero held-out
targets**, so the comparison is a floor effect: the test cannot separate the rules. That is an underpowered
substrate test (three-map targets, 120 evaluations, a different move grammar), **not** evidence that the
method fails to transfer. The honest conclusion is "not established", and the next run needs a larger
budget or shorter targets before any transfer claim is made.

## Limits
Two constructed substrates; 16 held-out targets each; one host; no external reviewer; 0 independent reproductions.
