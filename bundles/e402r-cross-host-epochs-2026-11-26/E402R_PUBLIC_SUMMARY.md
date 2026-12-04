# E402-R — Cross-Host Epoch Rotation

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict: `CROSS_HOST_EPOCH_ROTATION_SUPPORTED`.**

Two epochs (8 entries) were written to the local host and to 45.76.169.191; each epoch root is signed
and notarized with the previous root. **Only the remote copy** was fetched and verified: entries,
8/8 per-epoch proofs, the root chain and both receipts, with the local replica unavailable.

| measure | value |
|---|---|
| remote-only | **8/8** signatures, chain **True**, **8/8** proofs |
| replication | **8** identical lines |
| epoch chain | **True** (2 roots) |
| old epoch after rotation | **True** |
| wrong epoch / tamper / truncation | **rejected** |
| auditor | clean **12/12 checks passed**, tampered **10/12 checks passed** |
| model calls | **0** |
