# E334 — Buying Disjointness

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL** · **Verdict: DISJOINTNESS_PURCHASE_SUPPORTED**

E318 showed that the certificates a learner issues overlap, so one lie can deny several. E334 shows
the overlap can be removed by construction: with **22.3 fresh labels per added
certificate**, four row-disjoint certificates are built in **100%** of cells. One lie then
denies **25.0%** of them, against **57.3%** for four free
certificates and **41.1%** for eight — disjointness, not volume. The hitting number
rises from **2.125** to **4.0**.

0 model calls, $0 API, one host. Limits: constructed worlds; greedy-minimal certificates; a fixed
label budget; decoy panels measured separately; external reviewer NOT OBTAINED.
