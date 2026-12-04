# E354 — The Minimal Out-of-Class Drift Blind Spot

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL** · **Verdict: NOT_SUPPORTED**

The certificate detects every in-class drift (**24/24**) — but a
one-row out-of-class change is detected with probability **2.64%** on average
(max 7.42%), and a two-row change with **5.20%**.
Those probabilities are exactly m/256 and 1−C(254,m)/C(256,m): the certificate has **no advantage** over
a random lease of the same size against a minimal out-of-class difference. Reaching 95% detection needs
**244.0** rows, a mean of **39.64x** the certificate. The
pre-registered ">=20x in every instance" gate missed one 19-row certificate (12.84x),
so the sealed verdict is **NOT_SUPPORTED**; H1/H2/H3/H5 hold and H4 failed on that instance.

0 model calls, $0 API, one host. Limits: constructed worlds; two exhaustive classes; greedy certificate;
information-theoretic detection; external reviewer NOT OBTAINED.
