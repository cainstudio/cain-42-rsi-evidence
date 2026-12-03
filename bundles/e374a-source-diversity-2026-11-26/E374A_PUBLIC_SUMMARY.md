# E374-A — Source Diversity Repairs Partial Correlation

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL** · **Verdict: NOT_SUPPORTED** (mechanism supported; the correlated-majority gate missed by one)

A source majority repairs a partially correlated source: one 25%-correlated source verifies
**2/24 · 4/24**;
adding two clean sources raises it to **21/24 ·
20/24** (+19/+16), with **0 false accepts**. Three sources corrupt on
disjoint quarters verify **19/24 ·
22/24**. But three sources sharing the same fault verify
**4/24 · 5/24** —
diversity, not the number of voters, is what buys the repair. The verdict is NOT_SUPPORTED because the p5
correlated-majority arm reached 5/24 (gate 4) and replication reached 4/12 (gate 2). 192 episodes, 0 model calls.

Limits: constructed worlds; designed data coalition; one 5% fault; majority-label model; uniform audit;
external reviewer NOT OBTAINED.
