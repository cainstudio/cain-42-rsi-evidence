# E380-M — One Governed Shared Memory

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL** · **Verdict: GOVERNED_SHARED_MEMORY_VERIFIED**

Eight agents in one trust domain wrote **240** actions, records and results; **8/8**
read every peer record. **1920/1920** visible records expose uncertainty,
verification status, writer fingerprint and chain position. **0** cross-tenant records
leaked over 200 probes; **0** memory hits granted authority and memory-only actions were
refused; **125/125** malformed or revoked writes were refused; a direct
storage flip breaks the chain. Scale: **20,000** records, read p95 **33.966 ms** on one host.
0 model calls.

Limits: single-host SQLite reference implementation, not deployed; isolation is a query boundary; study-derived
keys; uncertainty presence verified, not honesty; external reviewer NOT OBTAINED.
