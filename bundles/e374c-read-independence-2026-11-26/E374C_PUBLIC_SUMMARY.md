# E374-C — Read independence: a majority of reads is not a quorum if the reads share the fault

**Verdict: NOT_SUPPORTED_READ_INDEPENDENCE** · AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL

48 episodes, 24 instances x OUTSIDE/INSIDE, 5% noise (shared or independent):

| policy | wrong mean | false-rev mean | final exact | labels/use |
|---|---|---|---|---|
| INDEP_R3 | 19.44 | 9.08 | 31/48 | 99.3 |
| SINGLE_SHARED | 54.21 | 5.44 | 5/48 | 34.2 |
| SHARED_R3 | 54.21 | 5.44 | 5/48 | 102.6 |
| **DUAL_SOURCE** | **2.31** | **0.00** | **48/48** | 197.8 |
| DUAL_WORLD | 52.54 | 6.60 | 6/48 | 205.2 |

**The result is negative as pre-registered, and the negative is informative.** At 5% noise, three **independent** reads are not enough over a 60-use mission (31/48 exact). A **shared** 5% fault makes the three-read majority exactly as bad as one read (5/48). A **clean second source** repairs a source-specific fault (48/48 exact, 0.00 false revocations) at twice the reads. A **world fault shared by both sources defeats it** (6/48). H2/H3/H5 are supported; H1, H4 and H6 fail; the verdict is not relabelled.
