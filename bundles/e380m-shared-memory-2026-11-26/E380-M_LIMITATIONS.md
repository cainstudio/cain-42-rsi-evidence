# E380-M — Limitations

- single-host reference implementation with a SQLite store (WAL); not deployed and not a distributed service
- tenant isolation is a query boundary on one database, not a separate deployment or cryptographic enclave
- agent keys are derived from a study seed; real identity/KMS is not solved
- uncertainty is agent-supplied and only its presence is verified, not its honesty
- 20,000 records on one host; latency is local SQLite latency, not a network SLA
- one host; 0 model calls; engine source withheld; external reviewer NOT OBTAINED
