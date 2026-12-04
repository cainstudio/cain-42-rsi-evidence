# E396-R Limitations

- Four real in-process PBFT engines; four replica apply logs in one process, not a distributed state machine across hosts.
- The custodian is a software Ed25519/AES key service, not an HSM; its key is in process memory.
- Destruction removes the wrapped key; the ciphertext remains in the replica logs (key-level erasure).
- The auditor verifies signatures, chains, quorum receipts and the custodian log, not the truth of a record.
- 0 model calls; external reviewer NOT OBTAINED; no third-party audit.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
