# E400-R — Chained Epoch Roots

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict: `CHAINED_EPOCH_ROOTS_SUPPORTED`.**

The log rotates its Merkle root in three epochs; each epoch header commits the previous root and is
signed and notarized. An entry from epoch 1 remains provable after epoch 3 exists; a proof against the
wrong epoch, a tampered header and a truncated epoch are rejected.

| measure | value |
|---|---|
| epoch proofs | **12/12** |
| root chain | **True** |
| old-epoch proof after rotation | **True** |
| wrong epoch / tampered header / truncation | **rejected / rejected / rejected** |
| auditor | clean **11/11 checks passed**, tampered **9/11 checks passed** |
| model calls | **0** |
