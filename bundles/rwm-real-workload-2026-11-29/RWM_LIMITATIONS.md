# RWM Limitations

- This is OUR OWN production traffic (three sites), not a customer's data. No customer data was available or used; the run is real, the provenance is ours.
- The window is the last 8,000 lines of a live log at run time; the log rotates and the window is not reproducible byte-for-byte, but the window root and rows are bound in the bundle.
- The redaction salt is destroyed after the run; only its SHA-256 commitment is published, so IP hashes cannot be reversed from the bundle.
- The enforcement boundary is the production JIT issuer on loopback, not a separate network hop or a third-party gate.
- One host, one SQLite file, one 30-second permit TTL.
- 0 model calls; external reviewer NOT OBTAINED; no third-party audit; not general RSI.

- No customer data was available or used; this is this host's own production traffic.
- The live window rotates; the raw lines are never published, only the rows and the window root.
- Redaction is pattern-based; a novel secret format could pass. The run's own gate checks for residual patterns but cannot prove absence.
- The boundary is the production JIT issuer on loopback, not a separate host or a third-party gate.
- One host, one SQLite file, a 30-second permit TTL.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
