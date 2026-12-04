# E382-F — Federated Governed Memory across Trust Domains

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL** · **Verdict: FEDERATED_GOVERNED_MEMORY_SUPPORTED**

Inside a trust domain every agent reads every peer record (A **30/30**, B **19/19**). Across domains, a foreign reader gets **0** without a signed grant; a scoped A→B grant (action/result, m1) exposes exactly **20/30**; revocation returns to **0**; forged, expired and wrong-grantee grants expose nothing; cross-domain writes are refused; every hit is non-authorizing; chains verify and tamper is detected. 0 model calls.

Limits: constructed, one host, one SQLite database; a grant is a read scope, not a trust transfer; tamper is detected on read; external reviewer NOT OBTAINED.
