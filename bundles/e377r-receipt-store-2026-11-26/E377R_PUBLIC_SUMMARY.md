# E377-R — The Receipt Store

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict: `RECEIPT_STORE_DUPLICATE_AUDIT_SUPPORTED`.**

E374-L proved a reclaim creates no second commitment; it could not show what the quorum received.
E377-R records every anchor attempt and its receipt. A leader is killed **after** storing the receipt
and before writing the batch results; a survivor reclaims and re-anchors the same digest.

| measure | value |
|---|---|
| crash arm | **8 lifts, 2 roots, 3 receipts** |
| duplicate submission | **one digest, two attempts** (sequences 813684 / 813691) |
| both receipts | **NOTARIZED**, same digest |
| proofs / chain | **8/8**, valid |
| store retrieval | every receipt retrievable by sequence |
| healthy arm | 2 roots, **one attempt each** |
| model calls | **0** |

The quorum committed the same digest **twice** (two sequences). That is one commitment, not two.
