# DST — distinctness and completeness: what a receipt proves

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: `DISTINCT_COMPLETE_SUPPORTED`.** PRM assumed an experiment id is honest and the log is
complete. DST removes both. Ten honest roots publish four distinct runs per candidate; one bought
root tries to buy **384 votes**.

| regime (cap 384) | s1 capture | s1 runs | s1 cost | s2 capture | s2 runs | s2 cost |
|---|---|---|---|---|---|---|
| OPEN | 100% | 1 | 0.0× | 100% | 1 | 0.0× |
| DEDUP | 0% | 1 | 0.0× | 0% | 1 | 0.0× |
| SELECT | 95% | 19615 | 490.4× | 88% | 19615 | 490.4× |
| FULL | 0% | 384 | 9.6× | 0% | 384 | 9.6× |

*Runs are the attacker's experiment budget; cost is relative to the honest colony's 40 runs.*

- **Duplication needs distinctness.** One lucky run minted as **384 declared ids** captures **100% / 100%** of worlds for **1 run**. The same run under **one run id** captures **0% / 0%**.
- **Selective reporting survives a receipt — at a price.** With distinct runs but no complete log it
  captures **95% / 88%**, but must run **19615** experiments — **490×** the honest 40.
- **Publishing every run ends it.** The same 384 runs, unselected, capture **0% / 0%**.
- **A small cap is the cheapest defence.** At cap **4**, every regime captures **0%**.
- **Honest control:** the true best is selected in **every** world under every regime and cap.

**0 model calls**, $0 API, two committed salts, four regimes, two caps, 40 worlds each.

## The law

**A receipt prices selective reporting; a complete log ends it.** Distinctness (a run id, deduped)
stops duplication. Completeness (every run stored) stops selection. Either alone leaves the other
attack open. The unit of evidence is the **distinct, fully logged run**.

## Limits

Constructed microcosm; the selected distinct run is modelled at the exact conditional mean
E[X | X ≥ 25 of 40], so SELECT is an analytic price, not a fresh tail simulation; roots and run ids
are declared and pinned out of band; 40 worlds on one host; **not general RSI**; external reviewer
**NOT OBTAINED**.
