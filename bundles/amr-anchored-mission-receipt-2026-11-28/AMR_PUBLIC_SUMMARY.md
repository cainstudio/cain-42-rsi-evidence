# AMR — The anchored, key-scoped mission receipt

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict: `ANCHORED_SCOPED_RECEIPT_SUPPORTED`** (preregistered, sealed, two committed salts).

GMR proved a receipt needs a **plan declared before the mission**. AMR adds the other half of
the doctrine: **authority is a lease, not a permission** — a valid signature does not prove the
signer was allowed to sign *that* step.

- Root-signed header declares every key with a **role, a step range and an expiry epoch**.
- Steps 0–2 are signed by `mission-a`; steps 3–6 by `executor-b`, whose window closes at epoch 1
  and which is retired in the close record.
- Each receipt root is **notarized by the live 4-replica Quorum-QaaS** (`cain-mr-03`), then
  re-verified offline: sequences **966444** and
  **966452**, both `NOTARIZED`; a one-character tampered digest is not.
- A **second host** (`dc1d323a8bd1…`) re-verifies both receipts and both
  anchors and returns the same heads.

**The attack table is the result.** The scoped verifier rejects **11/11**
classes on both salts. A verifier that checks only signatures and the chain still accepts exactly four:

| class the signature-only verifier accepts | why |
|---|---|
| truncate the tail | no declared length |
| alter the declared plan | no plan binding |
| **delegate signs step 1** | signature is valid, the key was never scoped there |
| **delegate signs at epoch 2** | signature is valid, the key's window had closed |

**A valid key used outside its authority is the gap.** Binding role, range and epoch to the key —
not inferring authority from the signature — closes it.
