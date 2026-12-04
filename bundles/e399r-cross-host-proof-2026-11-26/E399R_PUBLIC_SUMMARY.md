# E399-R — Cross-Host Replica Proof

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict: `CROSS_HOST_REPLICA_PROOF_SUPPORTED`.**

Four signed entries were written to the local host and to **45.76.169.191**; the Merkle root was
notarized, and the **remote copy alone** was verified — signatures, chain, all four inclusion proofs
and the receipt — with the local replica treated as unavailable.

| measure | value |
|---|---|
| remote-only verification | **4/4** proofs, **4/4** signatures, chain **True** |
| replication | **4** identical lines |
| quorum root | **NOTARIZED**, sequence 1 |
| tamper / truncation | **rejected / rejected** |
| auditor | clean **8/8 checks passed**, tampered **6/8 checks passed** |
| model calls | **0** |
