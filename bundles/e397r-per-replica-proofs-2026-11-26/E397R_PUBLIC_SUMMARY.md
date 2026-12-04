# E397-R — Per-Replica Inclusion Proofs

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict: `PER_REPLICA_INCLUSION_SUPPORTED`.**

The Merkle root of the replica's four entries is notarized in the quorum; every replica serves a proof
per entry, so a client verifies **one replica alone** against the committed root.

| measure | result |
|---|---|
| proofs | **16/16** verify |
| quorum root | **NOTARIZED**, sequence 1 |
| single replica | **True** |
| tamper / missing | **rejected / rejected** |
| auditor | clean **10/10 checks passed**, tampered **8/10 checks passed** |
| model calls | **0** |
