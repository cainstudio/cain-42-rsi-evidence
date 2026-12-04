# E382-F — Limitations

- constructed agents and records on one host; a single SQLite database per run
- the grant is a read scope, not a trust transfer; it never authorizes an action
- signatures and chains detect tampering on read; they do not prevent a write to the file
- tenant isolation here is two domains in one store, not a distributed multi-host guarantee
- 0 model calls; engine source withheld; external reviewer NOT OBTAINED
