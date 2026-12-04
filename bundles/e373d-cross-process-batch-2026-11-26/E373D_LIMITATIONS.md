# E373-D Limitations

- Live study: the QaaS cluster was reachable at run time; receipts and proofs verify offline.
- Two OS processes on one host share one SQLite file (WAL); this is not a multi-host or network boundary.
- A claimed batch whose leader dies is never accepted: submitters fail closed at the hard deadline; crash recovery of a claimed batch is not implemented.
- The commitment is computed before the chain insert; the chain (BEGIN IMMEDIATE across processes) and the proof are checked separately.
- The anchor is a study anchor on cain-mr-03 (quarantined for customer anchoring), not a customer safety claim.
- 0 model calls; external reviewer NOT OBTAINED; no third-party audit.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
