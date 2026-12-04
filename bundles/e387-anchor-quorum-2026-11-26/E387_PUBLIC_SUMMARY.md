# E387 — The anchor's own quorum

**Verdict: ANCHOR_QUORUM_LAW_SUPPORTED** · AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL

E382/E385 showed a fork needs an independent, fresh anchor. E387 asks who anchors the anchor.

| policy | witnesses n | quorum Q | tolerates (Q-1) | cost (signature checks) |
|---|---|---|---|---|
| SINGLE | 1 | 1 | 0 | 1 |
| MAJ4 | 4 | 3 | 2 | 3 |
| ALL4 | 4 | 4 | 3 | 4 |
| MAJ7 | 7 | 4 | 3 | 4 |
| BFT7 | 7 | 5 | 4 | 5 |
| ALL7 | 7 | 7 | 6 | 7 |
| MAJ10 | 10 | 6 | 5 | 6 |
| BFT10 | 10 | 7 | 6 | 7 |
| ALL10 | 10 | 10 | 9 | 10 |

**The law.** A single anchor is one point of trust: one colluding operator signs the forked head and the
reader is fooled (**100%** at c=1). A witness quorum is fooled only when the colluders reach **Q**, so it
tolerates **Q-1** colluders, at a cost of **Q** signature checks per read. Independence is the assumption:
a quorum of representatives of the same operator is one colluder, not Q witnesses.

24 sealed stores · 8 development stores · 0 model calls · $0 API · 0 weights. Engine source withheld; the
standalone verifier rebuilds every chain and recomputes every boundary.
