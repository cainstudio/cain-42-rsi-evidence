# E372-A — Source Independence vs the World

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL** · **Verdict: SOURCE_INDEPENDENCE_SUPPORTED_WORLD_OUT_OF_SCOPE**

An independent source repairs a source-specific fault: with only the data source corrupted, the data
claim is **0/24 · 0/24**
but failover to the clean anchor is **21/24 ·
20/24** with **0 false accepts**. A **world fault** is out of
scope: both sources see it, failover **0/24 · 0/24**. A corrupted anchor cannot fail over: **0/24 · 0/24**.
Clean control **23/24 · 23/24**.
192 episodes, 0 model calls.

Limits: constructed worlds; designed data coalition; one 5% mask; anchor independence assumed;
uniform audit; external reviewer NOT OBTAINED. Independence is a property of the source, not the voter.
