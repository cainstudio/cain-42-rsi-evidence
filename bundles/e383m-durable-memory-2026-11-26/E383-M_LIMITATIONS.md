# E383-M — Limitations

- single host; SQLite WAL with synchronous=FULL; not deployed and not a distributed service
- tenant isolation is a store boundary on one database, not a separate deployment or enclave
- agent keys are derived from a study seed; real identity/KMS is not solved
- conflict resolution is visibility only: the store never chooses a winner
- uncertainty is writer-declared and only its presence is verified
- one host; 0 model calls; engine source withheld; external reviewer NOT OBTAINED
