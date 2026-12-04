# E394-M — Verifiable Compaction and True Erasure

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL** · **Verdict: VERIFIABLE_COMPACTION_SUPPORTED**

Compacted **100** of **200** signed records into a certified Merkle prefix: the auditor
reproduces the signed root from pre-deletion hashes (**True**), the retained suffix still chains from the
certified tail (**True**), erased payload markers are gone from the database and WAL
(**0**), retained markers remain (**100**), and the file shrank
**77824 -> 45056 bytes (-42.11%)**. 0 model calls.

Limits: single host; backups/page cache/replicas not covered; the certificate proves existence, not truth;
external reviewer NOT OBTAINED.
