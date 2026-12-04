# E381-M Limitations

- Constructed agents, missions and records; one SQLite file on one host.
- The shared view is append-only and signed; a tampered row is detected on read, not prevented by the store.
- Confidence is the writing agent's declared value; the store does not calibrate it.
- Contradiction is lexical (same mission+key, different value string); semantic entailment is not modelled.
- Per-tenant isolation is enforced by the store on read and write; it is not a distributed multi-host guarantee.
- 0 model calls; external reviewer NOT OBTAINED; no third-party audit.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
