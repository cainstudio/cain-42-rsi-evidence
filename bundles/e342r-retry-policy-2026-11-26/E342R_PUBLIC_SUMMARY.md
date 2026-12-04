# E342-R — Retry Policy for a Flaky Purchase Source

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL** · **Verdict: RETRY_POLICY_FRONTIER_MAPPED**

When the purchase source is flaky, **how** you retry matters. Persistent capture cannot be retried
into success (**0%**), but a four-label probe detects
**48.6%** of captured attempts and cuts labels by **24.3%**.
Intermittent capture is different: three retries lift success from **45.8%**
to **83.3%**, and health-gating keeps **83.3%**.
When capture is rare, a probe is overhead: **+4.3%** labels for four probes. No
policy retained a wrong family.

0 model calls, $0 API, one host. Limits: constructed worlds; per-attempt capture model; deterministic
probes; three-attempt cap; external reviewer NOT OBTAINED.
