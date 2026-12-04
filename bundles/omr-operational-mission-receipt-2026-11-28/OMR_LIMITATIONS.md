# OMR Limitations

- The decisions are live gateway decisions; the campaign itself is six published scenarios, not a random sample.
- A seal proves what the gateway decided and that it is bound to this step; it does not prove the decision was wise.
- The anchor is the vendor-operated Quorum-QaaS on cain-mr-03 in one administrative domain.
- The cross-host check is a second machine in the same administrative domain.
- The attacker holds the receipt's delegated key and can read the seals; the gateway's decision key is out of reach.
- External reviewer NOT OBTAINED; no third-party audit; not general RSI.
- AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL

- Two scenario ids were invalid on the first launch (HTTP 400); corrected before the published run.
- The gateway key is pinned at run time from /fabric/omega-seal; key rotation is not modelled.
- External reviewer NOT OBTAINED; no third-party audit; not general RSI.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
