# E388 — The quorum safety-liveness frontier

**Verdict: QUORUM_SAFETY_LIVENESS_FRONTIER_SUPPORTED** · AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL

E387 measured the safety boundary of a witness quorum (Q−1 colluders). E388 asks the other side: with f
colluders, how many honest witnesses may fail before the read cannot reach Q?

| policy | n | Q | safety (Q−1) | margin (n−Q) | margin at f=2 | availability at f=2, p=5% |
|---|---|---|---|---|---|---|
| SINGLE | 1 | 1 | 0 | 0 | - | 0.0% |
| MAJ4 | 4 | 3 | 2 | 1 | -1 | 0.0% |
| ALL4 | 4 | 4 | 3 | 0 | -2 | 0.0% |
| MAJ7 | 7 | 4 | 3 | 3 | 1 | 97.7% |
| BFT7 | 7 | 5 | 4 | 2 | 0 | 77.4% |
| ALL7 | 7 | 7 | 6 | 0 | -2 | 0.0% |
| MAJ10 | 10 | 6 | 5 | 4 | 2 | 99.4% |
| BFT10 | 10 | 7 | 6 | 3 | 1 | 94.3% |
| ALL10 | 10 | 10 | 9 | 0 | -2 | 0.0% |

**The law.** The same Q sets both sides. **Safety + zero-colluder margin = (Q−1)+(n−Q) = n−1.** The
2f+1 quorum of n=3f+1 has **zero** liveness margin at f (d_max = 0); a majority leaves
floor((n−1)/2) at f=0 and still one at f=2 for n=7/10. Raising Q buys one colluder and costs one honest
failure. Development-only selection chose **MAJ7** (safety 3, a 1-failure margin at f=2, 4 checks).

24 sealed stores · 8 development stores · 0 model calls · $0 API · 0 weights. Engine source withheld; the
standalone verifier recomputes every margin, availability and boundary.
