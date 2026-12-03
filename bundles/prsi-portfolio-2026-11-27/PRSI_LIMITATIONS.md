# PRSI Limitations

- Constructed exact-cover DNF substrate; deterministic agents, not LLM agents; 0 model calls.
- Portfolio aggregation is a vote over the top-k procedures' accepted claims; it raises recall by construction, so the false-accept test is the guard.
- Two salts on one host; one SQLite memory; tenant isolation is a query boundary.
- The 12 procedures are the pinned E423-R set; the top-k is chosen only on the selection pool.
- External reviewer NOT OBTAINED; no third-party audit; not general RSI.

- H1 and H3 are published failures; the salt-2 recovery is a descriptive measurement, not a preregistered win.
- The portfolio's false-accept rate is the any-of-three risk; it is not a calibrated probability.
- No external reviewer; no third-party audit; not general RSI.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
