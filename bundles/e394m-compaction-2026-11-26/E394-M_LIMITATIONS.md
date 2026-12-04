# E394-M — Limitations

- single host; SQLite file with VACUUM; not deployed
- the auditor needs the pre-deletion prefix hashes (a small commitment, not the payloads)
- erasure is byte-level for the payload as stored here; backups, page cache copies and replicas are not covered
- the certificate proves the prefix existed, not that its content was true
- 0 model calls; engine source withheld; external reviewer NOT OBTAINED
