# E392-M Limitations

- Two hosts in the same administrative domain (local + 45.76.169.191); the quorum is four real in-process PBFT engines, not the WAN cluster.
- The log is a JSONL file appended over SSH; a write is accepted only if both appends succeed, but there is no distributed transaction across the two files.
- Erasure is at the key level: the per-record data key is destroyed and the ciphertext is not scrubbed from the log. True byte-level erasure needs key rotation and compaction and is not claimed.
- The key store is a JSON file on both hosts; a host that kept a copy of the key could still decrypt. Key custody is not solved.
- The auditor proves integrity and quorum binding, not the truth of a record.
- 0 model calls; external reviewer NOT OBTAINED; no third-party audit.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
