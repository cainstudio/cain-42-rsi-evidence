# E358 — Two-layer drift defence (certificate + rotating sweep)

**Verdict: TWO_LAYER_DRIFT_DEFENCE_SUPPORTED** · AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL

A class certificate catches every in-class drift in round 1. A minimal out-of-class drift
(one flipped row) is invisible to it with probability 1 - m/256. Adding a rotating sweep of
**S = 32** rows per round over the 249 rows the certificate does not own closes
the hole **exhaustively**: every one-row and every two-row drift is detected within
**8 rounds** (the rotation cycle) in **24/24** instances.

- Mean certificate **7.00** rows; mean cycle **8.00** rounds.
- In-class drift: round 1 in **24/24**.
- One-row drift: **24/24** guaranteed within the cycle (all 256 rows checked per instance).
- Two-row drift: **24/24** guaranteed within the cycle (all 32,640 pairs checked per instance).
- An i.i.d. lease at the same cost detects only **66.7%** by the cycle horizon
  (measured Monte Carlo **66.6%**); rotation detects **100%**.
- A hidden random permutation has expected latency **0.55x** the strategic
  worst case.
- Guaranteeing detection within **8 rounds** costs **15.2%** of a
  full 256-row sweep on average (max **19.1%**).

0 model calls · $0 API · 0 weights changed. Engine source withheld; the standalone verifier
recomputes every table and hypothesis from the published rows.
