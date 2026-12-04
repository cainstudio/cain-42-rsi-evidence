# E346 — Exact Minimum Class Certificates

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL** · **Verdict: EXACT_MINIMUM_CLASS_CERTIFICATE_SUPPORTED**

E343's class certificates were sound but greedy. E346 computes the exact minimum over the same
exhaustively enumerated DNF classes (6,232 and 219,144 rules), proves optimality in
**24/24** instances inside a 75 s box, and measures how far the cheap
heuristic is from the optimum. Best-of-5 greedy was strictly larger in
**4/24** instances (max 3 rows, mean
0.29); the LP bound was always valid with a mean integrality gap of
0.75 rows. Mean exact solve: 8.4 s.

0 model calls, $0 API, one host. Limits: constructed worlds; two exhaustive classes; optimality is a
solver result; HiGHS behaviour can vary; external reviewer NOT OBTAINED.
