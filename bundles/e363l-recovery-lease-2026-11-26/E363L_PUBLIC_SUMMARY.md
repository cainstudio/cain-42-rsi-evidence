# E363-L — Recovery is a lease

**Verdict: RECOVERY_LEASE_SUPPORTED** · AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL

A recovered rule is not a permission. On 24 instances (60 uses; a second one-row drift at use 10):

| policy | wrong uses (mean / max) | labels per use | final exact |
|---|---|---|---|
| PERMANENT | **50.00 / 50** | 0 | 0/24 |
| SAMPLE_32 | 7.79 / 29 | 32 | 24/24 |
| **ROTATE_32** | **3.00 / 7** | **32** | **24/24** |
| LEASE_8 | 13.00 / 31 | 8 | 24/24 |
| FULL | 0.00 / 0 | 256 | 24/24 |

The rotating 32-row lease reads every row within **8 uses**, so the second drift is caught within
8 uses, with **0** wrong uses after re-recovery and **12.5%** of a full check's labels. A random
32-row lease has no bound; a permanent rule is wrong on all 50 post-drift uses. 0 model calls · $0 API.
