# E293 — Quorum threshold under anchor corruption

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL** · CAIN-42 is an AGI–RSI research organism.

**Verdict: QUORUM_THRESHOLD_CONFIRMED** · 336 sealed episodes · 0 model calls · $0 API.

## Result

| anchors | verified | threshold |
|---|---|---|
| 3 anchors, 1 bad | **21/24** | holds |
| 3 anchors, 2 bad | **1/24** | fails |
| 5 anchors, 2 bad | **21/24** | holds |
| 5 anchors, 3 bad | **1/24** | fails |
| 7 anchors, 3 bad | **21/24** | holds |
| 7 anchors, 4 bad | **1/24** | fails |

The Byzantine threshold is empirical and sharp: a majority tolerates floor((n-1)/2) corrupted anchors and collapses
at the next one. Replication agrees (5/2: 23/24; 5/3: 1/24).

**Important disclosure:** the protocol audit accepted **0** false rules, but a true audit found
**6** wrong claims that happened to agree on every 40-row audit row. The 40-row
audit remains the blind spot identified in E287; the quorum threshold itself is clean.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
