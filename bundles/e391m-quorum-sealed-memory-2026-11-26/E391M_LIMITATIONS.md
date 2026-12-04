# E391-M Limitations

- In-process PBFT quorum (four real engines), not the live WAN cluster; the memory log is one SQLite file on one host.
- Deletion is an append-only tombstone (logical redaction): the original entry remains in the log, hidden by the tombstone. True erasure needs encryption keys and is not claimed.
- Read grants are signed by a study grantor key; real identity/KMS is not solved.
- Retention hides expired records from the service view; the chain keeps them for the auditor.
- The auditor verifies signatures, the hash chain and the quorum receipt; it does not prove the truth of a record.
- 0 model calls; external reviewer NOT OBTAINED; no third-party audit.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
