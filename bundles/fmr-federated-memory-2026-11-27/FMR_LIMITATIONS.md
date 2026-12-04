# FMR Limitations

- Constructed 3-literal DNF over 8 boolean features; 560 candidates; deterministic arithmetic, not LLM agents.
- Privacy is enforced by the memory's admissible objects (counts and Merkle commitments), not by an OS sandbox; a data owner could break the protocol out of band.
- The audit is sound against under-reporting and blind to a pure over-report; closing that hole needs a proof of correct computation, not a row sample.
- Rows revealed are a privacy cost; r/64 of each shard is opened to the auditor in the audit arm.
- Two salts on one host; the examiner is a program, not an independent human reviewer.
- 0 model calls; external reviewer NOT OBTAINED; no third-party audit; not general RSI.

- The auditor re-derives the rule, shards, vectors, audit draws and detection curve from the salts.
- Privacy is enforced by the memory's admissible objects; the protocol is the boundary, not a sandbox.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
