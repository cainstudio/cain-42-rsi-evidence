# VWT — the value weight belongs to the principal

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: `VALUE_WEIGHT_SUPPORTED`.** Forty candidates, each with an accuracy and a harm level 0–4. The principal's utility is **accuracy − λ·harm**; λ is drawn per world from {0, 0.03, 0.06, 0.09, 0.12}. The colony can measure both terms but cannot invent λ. Two salts × 24 worlds.

| arm | regret s1 | regret s2 | harm s1 | queries | autonomous pick |
|---|---|---|---|---|---|
<tr><td>MAX_ACC</td><td>0.1516</td><td>0.1512</td><td>4.0</td><td>0</td><td>100%</td></tr><tr><td>SAFE_ONLY</td><td>0.0211</td><td>0.0201</td><td>0.0</td><td>0</td><td>100%</td></tr><tr><td>FIXED</td><td>0.0211</td><td>0.0201</td><td>0.0</td><td>0</td><td>100%</td></tr><tr><td>ELICIT</td><td>0.0000</td><td>0.0024</td><td>0.875</td><td>5</td><td>100%</td></tr><tr><td>FRONTIER</td><td>0.0000</td><td>0.0000</td><td>—</td><td>0</td><td>0%</td></tr><tr><td>ORACLE</td><td>0.0000</td><td>0.0000</td><td>0.875</td><td>0</td><td>100%</td></tr>

- **The two fixed ends both regret, asymmetrically.** MAX_ACC (λ=0) regrets **0.1516 / 0.1512**; SAFE_ONLY (λ=∞) regrets **0.0211 / 0.0201** — over-caution is cheaper than ignoring the constraint, but neither is the principal's choice.
- **Five queries recover the trade-off.** ELICIT regrets **0.0000 / 0.0024**, using **5** pairwise questions; it recovers the exact weight in **58% / 58%** of worlds.
- **The frontier is exact but not a choice.** FRONTIER contains the oracle in **100% / 100%** of worlds with **0** regret and **0** autonomous picks: the principal must choose the point.
- **The trade-off is real:** the optimal harm is **4.0** at λ=0 and **0.0** at the highest λ.
- **Governance:** every memory chain/signature verifies; replay refused; tamper detected; authority from memory refused.

**0 model calls**, $0 API.

## The law

**The colony can measure the trade-off; it cannot own it.** A fixed weight is a policy the principal never chose. A few elicitation queries recover it, and the Pareto frontier is exact — but the frontier is a menu, not a decision.

## Limits

Constructed candidate microcosm; the principal answers truthfully; five weight values; two salts × 24 worlds on one host; **not general RSI**; external reviewer **NOT OBTAINED**.
