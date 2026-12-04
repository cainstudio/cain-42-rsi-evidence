# TRG — the triage: where to spend the human reviewer

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: `TRIAGE_SUPPORTED`.** Forty candidates (20 genuine +0.20 improvements, 20 nulls), 24 verified trials then 24 fresh. A fresh-evidence gate and a 95%-sensitive / 70%-specific reviewer, composed in both orders. Twelve worlds per salt, two salts.

| arm | true / null s1 | true / null s2 | reviews s1 | gate audits s1 |
|---|---|---|---|---|
| GATE | 208 / 21 | 193 / 26 | 0 | 293 |
| HUMAN_ALL | 225 / 64 | 228 / 68 | 480 | 0 |
| **TRIAGE** | **193 / 7** | **182 / 7** | **229** | 293 |
| REVERSE | 193 / 7 | 182 / 7 | 289 | 227 |
| ORACLE | 240 / 0 | 240 / 0 | — | — |

- **The human alone leaks.** Reviewing every item finalizes **64 / 68** nulls; the gate alone finalizes **21 / 26**; the triage finalizes **7 / 7**.
- **The triage keeps most of the gate's true promotions:** **193 / 182** against **208 / 193**.
- **It spares the reviewer:** **229 / 219** reviews against **480 / 480**.
- **The outcome is order-insensitive; the cost is not.** TRIAGE and REVERSE finalize the same **193 / 7** and **182 / 7**, but gate-first spends **229** reviews against **289** and **219** against **296**.

**0 model calls**, $0 API. Every memory chain/signature verifies; replay refused; tamper detected; authority from memory refused.

## The law

**Put the human at the margin, not on every item.** A gate is cheap and blind to the near-miss; a human is expensive and leaks. Composed gate-first, the human sees only survivors, the nulls fall, and the review bill falls with them. The two filters commute in **outcome** — the same rule passes both — but not in **cost**: the order decides how many times you pay a human. Pay for judgment only where the machine is uncertain.

## Limits

Constructed 40-candidate microcosm; one fixed reviewer (0.95/0.70) and one fixed fresh gate; no fatigue, correlation or presentation effect; reviews and audits are counted, not priced; two salts × 12 worlds on one host; **not general RSI**; external reviewer **NOT OBTAINED**.
