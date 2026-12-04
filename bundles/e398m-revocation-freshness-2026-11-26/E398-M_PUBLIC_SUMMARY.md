# E398-M — A Grant's Cache Lifetime Is Its Exposure

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL** · **Verdict: REVOCATION_FRESHNESS_LAW_SUPPORTED**

Revocation at use 10, 30 uses, 40 sessions per policy: check-every-use accepts **0** post-revocation uses,
cache-once accepts **all 20 per session**, and a TTL of T admits **at most T−1** (descriptively: TTL 5 up to 4,
TTL 10 up to 9, cache-once up to 29 across all offsets). No pre-revocation use was denied. 0 model calls.

Limits: constructed sessions; revocation is a boolean observed at a check; the alignment sweep is descriptive;
external reviewer NOT OBTAINED.
