# SAP — the standing approval: authority is a lease, not a permission

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: `STANDING_APPROVAL_SUPPORTED`.** Forty candidates, twenty genuine improvements, twenty nulls; 24 verified trials, then 24 fresh trials. Twelve worlds per salt, two salts.

| arm | true / null s1 | true / null s2 | approvals s1 | audits s1 |
|---|---|---|---|---|
<tr><td>TRUST</td><td>240 / 240</td><td>240 / 240</td><td>0</td><td>0</td></tr><tr><td>PER_ITEM</td><td>240 / 240</td><td>240 / 240</td><td>480</td><td>0</td></tr><tr><td>STANDING</td><td>209 / 66</td><td>196 / 54</td><td>12</td><td>0</td></tr><tr><td>STANDING_FRESH</td><td>194 / 20</td><td>183 / 11</td><td>12</td><td>275</td></tr><tr><td>STANDING_CHALLENGE</td><td>194 / 66</td><td>183 / 54</td><td>12</td><td>209</td></tr><tr><td>ORACLE</td><td>240 / 0</td><td>240 / 0</td><td>0</td><td>0</td></tr>

- **Approving every item is not a control.** PER_ITEM finalizes the same **240** nulls as TRUST; it spends **480** approvals and changes nothing.
- **A standing policy is cheap and still leaks.** STANDING finalizes **209** true and **66** null with **12** approval.
- **Fresh evidence is the control.** Mandatory 24 fresh trials cut the nulls to **20** and keep **194** true, at **275** audits.
- **A captured challenger buys nothing.** Challenging only true promotions leaves the nulls unchanged (**66**), delays true ones (**194**), and spends **209** audits.
- **Revocation is a lease.** After the revocation slot the standing arms admit **0**; TRUST admits **48**.

**0 model calls**, $0 API. Every memory chain/signature verifies; replay refused; tamper detected; authority from memory refused.

## The law

**Authority is a lease, not a permission.** A standing policy is a scope, not evidence: it decides which promotions are in scope and it must be revocable. It cannot substitute for fresh evidence, and an approval that approves everything is a cost, not a control. A challenge window is only a control when the challenger does not own the thing being challenged.

## Limits

Constructed 40-candidate microcosm; the "human" approves every request; a declared weak challenger; one threshold and one fresh sample size; two salts × 12 worlds on one host; **not general RSI**; external reviewer **NOT OBTAINED**.
