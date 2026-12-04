# E368-A — The Common-Mode Limit

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL** · **Verdict: NOT_SUPPORTED** (negative result, published unchanged)

One shared fault flips every data and anchor oracle at once. Repair falls from
**17/24 · 20/24**
(independent) to **0/24 · 2/24** at a 2% common fault and **0/24 · 0/24** at 5% and 10%, with **0 false
accepts**. Attribution is not the problem: under the 5% fault it still finds the data colluders
(16/24 ·
21/24); the surviving honest oracles are
corrupted. The preregistered verdict is **NOT_SUPPORTED** because the independent baseline missed its
18/24 gate by one episode and the replication missed 9/12 by one. The limit is real; the baseline is
noisy. 192 episodes, 0 model calls.

Limits: constructed worlds; designed data coalition; one common mask; 2-of-3 anchor; uniform audit;
external reviewer NOT OBTAINED. Scope: governed collective correctness under Byzantine error — stacked
quorums do not buy independence.
