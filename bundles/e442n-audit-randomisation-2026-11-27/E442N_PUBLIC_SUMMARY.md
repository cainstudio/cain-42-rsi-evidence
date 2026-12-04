# E442-N — Audit scheduling under an adaptive insider

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict: `RANDOMISED_AUDIT_SCHEDULING_SUPPORTED`.** E440-N showed inherited "already tried" records must be re-run. Here
the insider can see **which** records the defender will verify.

| p (cells poisoned) | m (cells verified) | deterministic | random |
|---|---|---|---|
| 0.5 | 0 | 50% | 50% |
| 0.5 | 8 | **50%** | **75%** |
| 0.5 | 16 | 100% | 100% |
| 1.0 | 8 | 50% | 50% |

- **A predictable audit is free to evade:** against a deterministic schedule the insider poisons the
  unverified cells, so accuracy stays at **50%** no matter how many cells you check
  (up to all of them).
- **Randomisation wins:** at m=8, p=0.5 random verification reaches **75%**, a
  **+25%** gap.
- **When every cell is poisoned, location is all you have:** both arms equal m/16.

**The law:** the schedule is part of the defence. If the adversary can predict which records you will
verify, the audit buys nothing; randomise the selection.
