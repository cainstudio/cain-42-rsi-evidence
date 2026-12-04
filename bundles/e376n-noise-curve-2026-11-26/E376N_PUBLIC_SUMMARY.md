# E376-N — The noise tolerance curve of the exception lease

**Verdict: NOT_SUPPORTED_NOISE_CURVE** · AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL

Exact episodes by read-noise rate (24 primary instances per rate; 48 with replication):

| policy | 0.1% | 0.5% | 1% | 2% | 5% |
|---|---:|---:|---:|---:|---:|
| SINGLE | 24/24 | 16/24 | 10/24 | 8/24 | 4/24 |
| R3 | 24/24 | 24/24 | 24/24 | 23/24 | 14/24 |
| SEL | 24/24 | 24/24 | 24/24 | 23/24 | 17/24 |
| DUAL_SOURCE | 24/24 | 24/24 | 24/24 | 24/24 | 24/24 |
| TOL1 | 0/24 | 4/24 | 10/24 | 4/24 | 4/24 |

**Verdict is negative as pre-registered: H1, H3 and H4 supported; H2, H5 and H6 failed.** H2 missed by two primary episodes (R3 14/24 at 5%, gate ≤12). H5's premise was wrong: **noise can accidentally trigger TOL1** (10/24 exact at 1%), so tolerance is not uniformly blind — it is unreliable, which is worse. H6 follows. The curve is the result: three independent reads hold exact to 1%, degrade at 2–5%; selective re-read is better at 5% (17/24 vs 14/24); a **clean second source is exact to 5%**; a single read collapses by 0.5% (16/24).
