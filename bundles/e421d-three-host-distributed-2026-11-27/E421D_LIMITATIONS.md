# E421-D Limitations

- Three hosts in one administrative domain (the same operator's VPSs); not an independent party.
- Remote compute is a real separate OS process (different machine-id) but the operator controls all three hosts.
- The memory is a local SQLite chain replicated to two remote JSONL logs; no distributed transaction, no consensus on the log.
- The 2-of-3 agreement protects against one faulty reporter, not against two colluding hosts.
- Constructed microcosm (1009 values, six unary primitives, six examples per task); deterministic agents, not LLM agents.
- 0 model calls; external reviewer NOT OBTAINED; not general RSI.

- The two earlier completed reports are preserved (`E421D_RUN_REPORT.v1.json`, `.v2.json`); the only
  changes were report predicates and transport parsing (D1-D3), with salts and measurements unchanged.
- No external reviewer; no third-party audit; not general RSI.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
