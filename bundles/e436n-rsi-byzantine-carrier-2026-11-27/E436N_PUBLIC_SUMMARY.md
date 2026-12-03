# E436-N — RSI under a Byzantine memory

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict: `RSI_SURVIVES_BYZANTINE_CARRIER_SUPPORTED`.** Four generations each add 6 retrievable entries to one governed
memory; capability is the fraction of 24 classes whose entry can still be retrieved and verified.

| arm | G0 | G1 | G2 | G3 |
|---|---|---|---|---|
| honest | 25% | 50% | 75% | 100% |
| trust one index+store | 12% | 25% | 38% | 50% |
| union+hash (1 liar/axis) | 25% | 50% | 75% | 100% |
| union+hash (2 liars/axis) | 25% | 50% | 75% | 100% |
| no memory | 0% | 0% | 0% | 0% |

- Honest improvement: **+75%**.
- Trusting a Byzantine carrier: **50% below honest** — half the improvement is lost.
- **Union + pinned hash preserves the exact curve** at one and two liars per axis.

**The finding:** **the improvement survives the carrier only if the carrier is verified.** A growing
library is a form of RSI; if the agents trust one index and one store, the new entries are lost to
omission and forgery and the curve halves. Completeness (union) plus integrity (pinned hash) restores
the full curve, even with two liars on each axis.
