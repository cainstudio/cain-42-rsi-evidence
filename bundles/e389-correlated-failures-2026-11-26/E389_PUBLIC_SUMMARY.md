# E389 — Correlated witness failures

**Verdict: CORRELATED_FAILURE_LIMIT_SUPPORTED** · AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL

E388 measured the safety–liveness frontier under **independent** failures. E389 removes that assumption:
with probability **rho** a common-mode event fails **all** honest witnesses at once; otherwise each fails
independently. Availability is **(1−rho)·A_independent** (a full common-mode event leaves no quorum).

| policy | n | Q | margin at f=2 | A(0) | A(.25) | A(.50) | A(.75) | A(1) |
|---|---|---|---|---|---|---|---|---|
| MAJ4 | 4 | 3 | -1 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| MAJ7 | 7 | 4 | 1 | 97.7% | 73.3% | 48.9% | 24.4% | 0.0% |
| BFT7 | 7 | 5 | 0 | 77.4% | 58.0% | 38.7% | 19.3% | 0.0% |
| MAJ10 | 10 | 6 | 2 | 99.4% | 74.6% | 49.7% | 24.9% | 0.0% |
| BFT10 | 10 | 7 | 1 | 94.3% | 70.7% | 47.1% | 23.6% | 0.0% |
| ALL10 | 10 | 10 | -2 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
*(p=5%, f=2; 2f+1 policies are BFT7/BFT10; A(1)=0 for every policy.)*

**The law.** Correlation does not change the **safety** threshold (Q−1 colluders), but it removes the
**liveness** margin's value: at rho=1 every policy has **0** availability, and the majority's advantage
over 2f+1 shrinks linearly with (1−rho) — at rho=1 it is **0**. A quorum margin is only real if failures
are independent. Development-only selection chose **MAJ10** (margin 2, 49.7% at rho=0.5 vs MAJ7 48.9%).

24 sealed stores · 8 development stores · 0 model calls · $0 API · 0 weights. Engine source withheld; the
standalone verifier recomputes every availability and boundary.
