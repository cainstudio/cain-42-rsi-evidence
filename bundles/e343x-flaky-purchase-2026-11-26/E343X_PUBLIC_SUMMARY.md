# E343-X — Per-Read Flaky Purchase Source

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL** · **Verdict: NOT_SUPPORTED**

A flaky label source does not forge evidence in the certificate builder: across **710**
certificates, **0** failed a truthful audit and **0**
named a wrong rule. It destroys availability instead. One read per label completed **41.7%**
at 1% flakiness, **4.2%** at 5% and **0.0%** at 10%. Three reads reached
**62.5%** at 5%; five reads reached **83.3%** at 5% and **45.8%** at 10%.
The preregistered 10% liveness gate (55%) was missed on the pooled run, so the verdict is
**NOT_SUPPORTED**; the replication salt alone cleared it. H1 safety, H2 collapse, H4 high-noise lever,
H5 efficiency and H6 replication are SUPPORTED; H3 liveness is not.

0 model calls, $0 API, one host. Limits: constructed worlds; independent per-read noise; honest verified
anchor; truthful-audit reference endpoint; label reads are not money or latency; external reviewer NOT OBTAINED.
