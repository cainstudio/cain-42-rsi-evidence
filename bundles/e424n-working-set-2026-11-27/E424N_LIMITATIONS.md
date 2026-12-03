# E424-N Limitations

- Constructed retrieval microcosm: 256 integer records, 16-record buckets, a filter that selects one record.
- Deterministic agents; NOT LLM agents.
- All arms have the same total content (256 records); the solo agent holds all of them.
- The index is a key->bucket map, not learned reasoning; the study isolates retrieval under a working-set bound.
- The negative knowledge is the set of bucket candidates that fail the filter, verified before use.
- One host, one SQLite file per salt; tenant isolation is a query boundary.
- 0 model calls; external reviewer NOT OBTAINED; no third-party audit.
- Not general RSI; AGI NOT ESTABLISHED.

- The index is a key→bucket map, not learned reasoning.
- H3 is a published failure: 21.9% > 20%.
- Equal content is by construction; the study does not test unequal experience.
- No external reviewer; no third-party audit; not general RSI.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
