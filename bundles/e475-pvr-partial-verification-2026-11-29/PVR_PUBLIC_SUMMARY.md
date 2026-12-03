# PVR — verification when the verifier is imperfect

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: `NOT_SUPPORTED`.** A bought re-run detects a defect with probability q. Three q values (1.0, 0.8, 0.5),
nine worlds per salt, a 60-unit budget; total = surviving loss + verification spend.

| arm | total q=1.0 | q=0.8 | q=0.5 |
|---|---|---|---|
<tr><td>ORACLE_Q</td><td>26.3</td><td>114.0</td><td>163.0</td></tr><tr><td>STOP_Q</td><td>144.0</td><td>190.0</td><td>238.7</td></tr><tr><td>STOP_Q1</td><td>144.0</td><td>190.0</td><td>227.3</td></tr><tr><td>BUDGET_Q</td><td>144.0</td><td>190.3</td><td>227.3</td></tr><tr><td>BUDGET_Q1</td><td>144.0</td><td>190.3</td><td>227.3</td></tr><tr><td>ALWAYS</td><td>253.7</td><td>248.7</td><td>302.3</td></tr><tr><td>NEVER</td><td>303.3</td><td>275.0</td><td>319.7</td></tr>

- **q cancels in the ranking**: BUDGET_Q1 and BUDGET_Q are **identical** at every q — a constant factor cannot change an order.
- **The ranking wins while the verifier is accurate** (47% of NEVER at q=1, 69% at q=0.8) and still wins at q=0.5.
- **The q-aware threshold HURTS at q=0.5** (238.7 vs 227.3, and 225.3 vs 224.3): with a budget that is not binding,
  skipping a positive-expectation verification costs more missed defects than it saves.
- **Governance:** every world records q; every claim is signed; a tampered q is detected; no authority from memory.

**0 model calls**, $0 API, two committed salts.

## The law (and the negative)

**q cancels in the ranking; it matters in the decision to stop — but a simple threshold is the wrong lever when the budget is slack.**
At low q the colony's problem is not too much verification; it is that each verification detects less. Skipping them makes the loss worse.
