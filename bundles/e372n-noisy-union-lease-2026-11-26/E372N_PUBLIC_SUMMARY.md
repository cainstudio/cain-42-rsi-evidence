# E372-N — The noisy exception lease

**Verdict: NOISY_UNION_LEASE_MAPPED** · AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL

The E369-U union lease with independent per-read noise (48 episodes, 24 instances x OUTSIDE/INSIDE):

| policy | 0% wrong (mean) | 1% wrong (mean) | 5% wrong (mean) | 5% final exact | labels/use |
|---|---|---|---|---|---|
| SINGLE | 2.04 | 23.25 | 53.52 | 3/48 | 34.1 |
| R3 | 2.04 | 2.54 | 20.50 | 25/48 | 99.2 |
| SEL | 2.04 | 2.35 | 13.92 | 36/48 | 36.7 |
| TOL1 | 50.00 | 50.00 | 54.42 | 3/48 | 34.2 |
| FULL | 0.00 | 0.00 | 60.00 | 0/48 | 256.0 |

At 1% noise, a single read false-revokes the exception set in 48/48 episodes and ends exact in 25/48; R3 ends exact 48/48 with ≤2 false revocations per episode. At 5%, **even a full 256-row sweep with one read is destroyed** (0/48 exact) because a single noisy read corrupts the exception set; SEL is the best single-read budget at 36/48 exact for 36.7 rows/use. 0 model calls · $0 API.
