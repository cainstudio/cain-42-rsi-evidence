# RHV — the reviewing human's value: per-item approval is a classifier

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: `REVIEW_VALUE_SUPPORTED`.** Forty candidates (20 genuine +0.20 improvements, 20 nulls), 24 verified trials then 24 fresh trials. A per-item reviewer approves a real candidate with probability *a* and rejects a null with probability *d*. Twelve worlds per salt, two salts.

| arm (a, d) | true / null s1 | true / null s2 | reviews s1 |
|---|---|---|---|
<tr><td>TRUST</td><td>240 / 240</td><td>240 / 240</td><td>0</td></tr><tr><td>THEATRE</td><td>240 / 240</td><td>240 / 240</td><td>480</td></tr><tr><td>WEAK</td><td>238 / 194</td><td>239 / 186</td><td>480</td></tr><tr><td>TYPICAL</td><td>230 / 77</td><td>231 / 65</td><td>480</td></tr><tr><td>STRONG</td><td>230 / 13</td><td>231 / 9</td><td>480</td></tr><tr><td>SAFE_ONLY</td><td>171 / 0</td><td>179 / 0</td><td>480</td></tr><tr><td>STANDING_FRESH</td><td>199 / 20</td><td>212 / 17</td><td>12</td></tr><tr><td>ORACLE</td><td>240 / 0</td><td>240 / 0</td><td>0</td></tr>

- **A typical reviewer is weak.** (0.95, 0.70) finalizes **77 / 65** nulls — four times the fresh gate's **20 / 17**.
- **Approving everything is theatre.** (1.0, 0.0) finalizes exactly TRUST's **240 / 240** nulls for **480** reviews.
- **The break-even is specificity, and it is high.** The first symmetric accuracy matching the fresh gate on both axes is **0.93** and **0.91**, against the closed-form **0.917** and **0.929** (1 − fresh_null/240).
- **One axis is not enough.** Perfect specificity with 75% sensitivity finalizes **171 / 179** true (fresh: 199 / 212); 99% sensitivity with 20% specificity finalizes **194 / 186** nulls.

**0 model calls**, $0 API. Every memory chain/signature verifies; replay refused; tamper detected; authority from memory refused.

## The law

**A per-item human review is a classifier, and its safety is its specificity.** The value of a review is not that a human looked; it is that the human rejects bad candidates. Below the break-even specificity a reviewer is worse than no review, because it costs a review per request and still passes the nulls. A mechanical fresh-evidence gate is not a human substitute; it is a floor that a reviewer must beat on **both** axes.

## Limits

Constructed 40-candidate microcosm; a memoryless reviewer with fixed sensitivity and specificity; correlated error, fatigue and presentation attacks are not modelled; one threshold and one fresh sample size; two salts × 12 worlds on one host; **not general RSI**; external reviewer **NOT OBTAINED**.
