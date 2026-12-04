# E352-Q — Limitations

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

- Constructed exact-length DNF worlds; E306/E334 and the production paths are pinned by SHA-256.
- Two OS processes on one host share SQLite; not multi-host or a network boundary.
- The lifetime quota (3) and the rolling window (2 per 2 s for the test) are policy, not proofs of the right policy.
- The reason and ticket are recorded, not validated against an external ticketing system.
- The ledgers are hash-chained for detection in the verifier; SQLite itself is not tamper-proof.
- One host; 0 model calls; external reviewer NOT OBTAINED; no third-party audit.
- The quotas (3 lifetime, 2 per 2 s in the test) are policy, not proofs of the right policy.
- The reason and ticket are recorded and signed, not validated against an external ticketing system.
- The ledgers are hash-chained for detection in the verifier; SQLite itself is not tamper-proof.
- No third-party audit, no independent reproduction, no external reviewer.

AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL
