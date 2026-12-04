# E342 — An adaptive cascade under noise (public summary)

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

A two-level audit — read once, re-read on disagreement, split only if the re-read still
disagrees — dominated every fixed policy on true-claim liveness:

| noise | cascade false refusal | split-only | median-only | cascade detection |
|---|---|---|---|---|
| 1% | **0.2%** | 3.1% | 7.0% | 98.9% |
| 3% | **5.8%** | 25.1% | 36.3% | 98.7% |
| 5% | **22.5%** | 49.5% | 64.8% | 99.0% |
| 10% | **65.5%** | 86.5% | 93.1% | 99.5% |

It reads 80 labels at 5% noise against
54 for a three-pass row audit.

**The honest miss:** detection was 98.9% at 1% noise, under the
preregistered 99% gate. The cascade accepts a group when the first read agrees, so it inherits
the first partition's aliasing floor; H1 and H7 are published as failures.

Verdict **NOT_SUPPORTED**: five of seven gated hypotheses passed, and the supported result is
dominance on liveness at bounded read cost with a measured detection price.
