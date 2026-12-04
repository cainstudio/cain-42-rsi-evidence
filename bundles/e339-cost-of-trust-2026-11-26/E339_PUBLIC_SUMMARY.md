# E339 — Verify Cheaply or Re-identify Expensively

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL** · **Verdict: CHEAP_VERIFICATION_DOMINATES**

Two ways to check a claim before buying certificates: verify the claim's certificate, or re-identify
the rule from scratch. Both rejected every one of **24** captured wrong anchors and refused **0.0%**
of **48** correct ones. But the certificate check costs **16.6** rows against
**35.5** labels for a second identification (**47%**), and only
the certificate check pays for itself: **+429** net labels versus
**-931** for re-identification. A shared-lie re-identification accepted **100%** of
wrong anchors.

0 model calls, $0 API, one host. Limits: constructed worlds; modelled oracles; one second
identification, not a consensus; external reviewer NOT OBTAINED.
