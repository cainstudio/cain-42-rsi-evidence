# E393-M Limitations

- Four real in-process PBFT engines; two hosts in one administrative domain; the custodian is a software Ed25519 key, not an HSM.
- The quorum orders the entry payload digest before the append; the append itself is a file write on two hosts, not a replicated state-machine apply.
- Compaction overwrites the pre-compaction log; there is no secure-wipe guarantee on the underlying disk.
- A retained entry whose predecessor was destroyed keeps its original prev pointer; the checkpoint declares the destroyed set so the gap is auditable.
- The auditor verifies integrity, quorum receipts and declared omissions, not the truth of a record.
- 0 model calls; external reviewer NOT OBTAINED; no third-party audit.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
