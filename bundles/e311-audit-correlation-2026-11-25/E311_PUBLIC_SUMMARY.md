# E311 — Public summary

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**How independent must a verifier be?** E311 kept E306's exact answer and certificate fixed
and varied only how much of the identifier's lie set the auditor shares. A single auditor's
forgery of a captured certificate rises **0.0% → 1.0% →
8.0% → 32.9% → 100.0%** across 0/25/50/75/100%
overlap, while its acceptance of the true rule on honest certificates falls
**100.0% → 33.6% → 7.4% → 0.8% →
0.0%**.

A 2-of-3 quorum of audit panels is sound with one captured panel (**0.0%**
forgery) and fails with two (**100.0%**). Two partially correlated panels can
already outvote one independent panel: (100%, 50%, 50%) forges **37.1%**.

Constructed worlds; E306 engines pinned by SHA-256; 0 model calls; external reviewer
**NOT OBTAINED**.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL.**
