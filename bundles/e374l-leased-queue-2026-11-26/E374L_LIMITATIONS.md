# E374-L Limitations

- Live study: the QaaS cluster was reachable at run time; receipts and proofs verify offline.
- Two OS processes (plus a leader harness) on one host share one SQLite file (WAL); not a multi-host or network boundary.
- Reclaim is bounded by CAIN_JIT_BATCH_MAX_ATTEMPTS; an expired lease is reclaimed with the same batch_id and commitments, so the root is identical. A re-anchor of the same digest may still reach the quorum twice; no second commitment is created.
- Study-only fault injection (CAIN_JIT_BATCH_FAULT) kills the leader after the claim or after the anchor; it is off by default.
- The anchor is a study anchor on cain-mr-03 (quarantined for customer anchoring), not a customer safety claim.
- 0 model calls; external reviewer NOT OBTAINED; no third-party audit.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
