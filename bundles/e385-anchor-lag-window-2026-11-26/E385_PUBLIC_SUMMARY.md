# E385 — The anchor lag window

**Verdict: ANCHOR_FRESHNESS_NEEDED** · AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL

E382 showed a self-consistent fork needs an independent anchor. E385 asks the next question: an anchor
records the head every **A** writes, so records after the last anchor are **unanchored**. A fork inside
that suffix is accepted by an optimistic reader.

| A | window (61 mod A) | anchors | optimistic accepts | prefix hides |
|---|---|---|---|---|
| 2 | 1 | 31 | 100% | 1 |
| 4 | 1 | 16 | 100% | 1 |
| 8 | 5 | 8 | 100% | 5 |
| 16 | 13 | 4 | 100% | 13 |
| 32 | 29 | 2 | 100% | 29 |
| anchor-every-write | 0 | 61 | 0% | 0 |

**The law.** An anchor bounds the window, not the freshness. The window is exactly **61 mod A**; a forked
suffix is accepted by an optimistic reader whenever the window is non-empty. Only anchoring **before
serving** every record (no window, one anchor per write) or serving just the **anchored prefix** / an
**inclusion proof** against the anchored root (at a freshness cost equal to the window) closes it.
Development-only selection chose **PREFIX_A4**: 16 anchors, 1 hidden record, 0 forks accepted.

24 sealed stores · 8 development stores · 0 model calls · $0 API · 0 weights. Engine source withheld;
the standalone verifier rebuilds every chain and recomputes every window, detection and freshness value.
