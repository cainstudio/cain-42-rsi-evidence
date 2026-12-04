# GBX — verify the successor in your own browser

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

`verify-gmx.html` verifies the successor certificate's Ed25519 signature, the predecessor's signature,
and the monotone rules: no member dropped, no Merkle root or seal swapped, no `NOT_SUPPORTED` upgraded.
**16/16** checks on the real successor; each of the four
anti-retraction attacks fails at least two checks. The same module passes under Node v22.22.1.

No CAIN code runs in the browser. Record-level: integrity and internal consistency, not truth.
