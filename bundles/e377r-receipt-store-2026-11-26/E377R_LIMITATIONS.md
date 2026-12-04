# E377-R Limitations

- Live study: the QaaS cluster was reachable at run time; receipts verify offline.
- Two OS processes plus leader harnesses on one host share one SQLite file (WAL); not a multi-host or network lease.
- The receipt store records what this host sent and received; a receipt is evidence of the quorum's answer for that digest, not of the submitter's identity.
- A duplicate submission of the same digest may return the same or a new sequence; the study reports which and proves no second commitment.
- The anchor is a study anchor on cain-mr-03 (quarantined for customer anchoring), not a customer safety claim.
- 0 model calls; external reviewer NOT OBTAINED; no third-party audit.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
