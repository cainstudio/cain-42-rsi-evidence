# E338 — Repeated independent partitions (public summary)

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

One count-only partition is a sample and can hide a wrong rule. Repeating the audit with
independent partitions makes the alias probability `p` become `p^k`.

Measured on 48 identifications (24 captured, 24 honest):

- group 8 × 1: 95.8% detection at 0.15× row cost
- **group 8 × 3: 100.0% detection at 0.45× row cost, 0 false accepts, 0 honest refusals**
- group 8 × 6: 100.0% at 0.89×
- pairs × 2: 100.0% at 1.03×; pairs × 8:
  100.0% at 4.12×
- group 16 × 6: stuck at 95.8% because the surviving certificate is
  no wider than one group — repetition of an identical partition is not repetition

The independence prediction (1 − mean p³ = 99.8%) matched the observed
100.0%.

Verdict **REPEATED_PARTITION_AUDIT_SUPPORTED**: all seven gated hypotheses passed. The practical rule is to repeat
independent partitions **and** keep the group materially smaller than the certificate.
