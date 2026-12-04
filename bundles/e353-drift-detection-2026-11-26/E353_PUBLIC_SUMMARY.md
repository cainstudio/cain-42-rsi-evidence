# E353 — The Certificate as a Complete Drift Detector

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL** · **Verdict: CERTIFICATE_DRIFT_DETECTION_SUPPORTED**

A sound certificate excludes every wrong rule of its class, so re-reading its **6.25**
rows detects every in-class drift in **24/24** instances. A random
lease of the same cost detects the hardest rule only **53.9%** of the time; reaching
95% worst-case detection takes a mean of **26.3** rows — **4.05x** the
certificate (up to 6.14x). The class has a mean of **80**
near-duplicate rules (differing on ≤40 rows) that a short random lease almost never catches.

0 model calls, $0 API, one host. Limits: constructed worlds; two exhaustive classes; greedy certificate;
uniform random lease; in-class drift only; external reviewer NOT OBTAINED.
