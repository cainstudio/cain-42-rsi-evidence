# E340 — Pooled audits under a noisy verifier (public summary)

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

A count-only audit saves queries, but every label it reads can be wrong. On 48 fresh
identifications with independent label noise:

- 1% label noise: the row audit refused 16.3% of true claims;
  three group-8 passes refused **39.0%**
- 5% label noise: row 58.2%, pooled **92.4%**
- tolerance ±1 cuts pooled false refusals to 15.5% but drops
  detection to 83.5%; tolerance ±2 drops refusals to
  0.6% and detection to 29.7%
- six passes instead of three raise detection to 95.8% and raise
  false refusals to 29.9%

The false-refusal rate tracks `1 − (1 − eps)^(k·|X|)`: noise cost is set by how many labels the
audit reads, not by how many count queries it makes.

Verdict **NOT_SUPPORTED**: five of eight gated hypotheses passed. H1 missed a per-salt
exactness gate, H2's 1%-noise threshold was too optimistic, and H8 carried the H2 clause.
