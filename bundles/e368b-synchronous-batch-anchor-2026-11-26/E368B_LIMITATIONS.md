# E368-B Limitations

- Live study: the QaaS cluster was reachable at run time; receipts and proofs verify offline.
- Single process, one host: the ledger commit lock and the batch barrier are in-process; a multi-process deployment needs a shared queue and a distributed commit lock.
- The anchor is a study anchor on cain-mr-03, quarantined for customer anchoring; not a customer safety claim.
- Each lift's commitment is a statement commitment computed before the chain insert; the chain and the proof are checked separately.
- The batch waits for a full batch or a flush timeout; a timeout flushes a partial batch (measured separately).
- 0 model calls; external reviewer NOT OBTAINED; no third-party audit.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
