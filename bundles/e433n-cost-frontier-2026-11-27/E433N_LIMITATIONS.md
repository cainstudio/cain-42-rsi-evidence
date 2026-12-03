# E433-N Limitations

- Constructed retrieval microcosm: 256 records, 16-record buckets, one prefix match.
- Deterministic replicas; not LLM agents. Liars are the first f indexes and first g stores.
- Work counts index queries + payload inspections; hash computations are reported separately and not priced in wall-clock.
- g=3 is unrecoverable because no honest payload exists; a hash verifies, it cannot recreate.
- f=3 with g<3 is recoverable only by a full scan; the index provides no complete candidate set.
- One host; 0 model calls; external reviewer NOT OBTAINED; no third-party audit.
- Not general RSI; AGI NOT ESTABLISHED.

- D1: work in v1 omitted ids scanned; v2 counts it and uses fresh salts. v1 is preserved.
- D2: an analysis-ordering bug in the cheapest-policy helper was fixed before the v2 report.
- No external reviewer; no third-party audit; not general RSI.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
