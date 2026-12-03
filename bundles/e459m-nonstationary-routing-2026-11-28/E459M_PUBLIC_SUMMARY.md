# E459-M — Nonstationary governed routing

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: `NONSTATIONARY_GOVERNED_ROUTING_SUPPORTED`.** Six of six run hypotheses held.

The colony learns which agent to trust per task family from signed, verified outcomes. At a hidden
point the family-0 specialist degrades from **0.90 to 0.35** and a weak agent rises to **0.90**. The
colony must notice, re-route, and bound the damage.

| post-change solves (of 288) | salt 1 | salt 2 |
|---|---|---|
| oracle (upper bound) | 259.5 | 258.9 |
| **CUSUM detector** | **242.1** | **240.0** |
| sliding 32 | 226.9 | 229.7 |
| static | 215.2 | 216.6 |
| UCB1 | 202.8 | 202.9 |
| amnesiac (no memory) | 150.1 | 152.8 |

CUSUM recovers **93.3%** and **92.7%**
of the oracle's post-change total, and detects **47/48** and **40/48** change
worlds within 48 attempts. Only the memory carries the evidence: the amnesiac policy reaches
**150.1** and **152.8**.

**The cost of watching is bounded.** On 48 stationary control worlds per salt the detector raises
**0.96** and **1.21** family alarms on average
(max **5** and **6**). **Salt 2 sits at both
preregistered gates** — 40/48 detections and max 6 false alarms — and that is reported, not smoothed.

**576** signed attempts per salt; the CUSUM policy **replays exactly** from the signed stream
(490 = 490 and
484 = 484); chain and every signature verify;
tenant isolation, replay and tamper probes refuse; **0 model calls**, $0 API.

## Why this matters

A learned policy is only as good as the world it was learned in. The colony now **notices when the
world changes**, re-calibrates only the affected family, and pays a measured, bounded price for
watching a world that did not change.
