# E368 — Correlated Audit Error

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL** · **Verdict: CORRELATED_AUDIT_LIVENESS_SUPPORTED**

Two of the three audit oracles share a systematic error channel. At 5% the truthful audit's acceptance
falls from **21/24** to **5/24**,
at 10% to **2/24**, with **0**
and **1** false accepts: the failure is **denial**, not forgery.
Independence is required at every layer — data, audit, anchor. 0 model calls.

Limits: constructed worlds; one shared channel; reference audit; external reviewer NOT OBTAINED.
