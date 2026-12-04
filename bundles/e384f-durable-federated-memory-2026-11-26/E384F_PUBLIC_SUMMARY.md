# E384-F — Durable Federated Governed Memory

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL** · **Verdict: DURABLE_FEDERATED_MEMORY_SUPPORTED**

The federated boundary survives restart: 16 records across 3 restarts, both chains valid; the scoped A→B grant still exposes **10/10**; after revocation and a restart **0**; a replayed nonce is refused; forged/expired/wrong grants expose 0; cross-domain writes are refused; every hit is non-authorizing. 2 salts, 0 model calls.

Limits: constructed, one host, one SQLite database; a grant is a read scope; tamper is detected on read; external reviewer NOT OBTAINED.
