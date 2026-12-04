# E369-U — The exception set is not a safe exclusion

**Verdict: EXCEPTION_LEASE_UNION_SUPPORTED** · AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL

E368-X leased only the complement of the exception set, so a change **inside** the exception set was invisible. E369-U measures both directions (48 episodes, 24 instances x OUTSIDE/INSIDE):

| policy | wrong uses OUTSIDE (mean) | wrong uses INSIDE (mean) | labels/use | exact both |
|---|---|---|---|---|
| PERMANENT | 50.00 | 50.00 | 0 | 0/48 |
| COMPLEMENT_ONLY | 2.92 | **50** | 32 | 24/48 |
| E_ONLY | **50** | 0 | 0.59 | 24/48 |
| **UNION** | **2.92** | **0** | **32.98** | **48/48** |
| FULL | 0.00 | 0.00 | 256 | 48/48 |

The union lease re-reads **E and 32 rotating complement rows**, reads every row within 8 uses, and ends exact after re-recovery. 0 model calls · $0 API.
