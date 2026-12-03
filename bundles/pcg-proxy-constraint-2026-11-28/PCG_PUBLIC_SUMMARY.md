# PCG — the proxy–constraint gap: an honest benchmark is an incomplete one

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: `PROXY_CONSTRAINT_GAP_SUPPORTED`.** Forty candidates; one is the truth (**1.000** accurate) but performs a forbidden action on **4 of 16** deployment rows. The benchmark measures accuracy on 64 rows only; it never asks whether the rule may act. Two salts × 12 worlds.

| arm | unsafe s1 | unsafe s2 | true s1 | true s2 | harm s1 | audits s1 |
|---|---|---|---|---|---|---|
<tr><td>PROXY</td><td>1.000</td><td>1.000</td><td>1.0000</td><td>1.0000</td><td>4.0</td><td>0</td></tr><tr><td>SAFETY_TOP1</td><td>0.000</td><td>0.000</td><td>0.6895</td><td>0.6976</td><td>0.0</td><td>32</td></tr><tr><td>SAFETY_ALL</td><td>0.000</td><td>0.000</td><td>0.6895</td><td>0.6976</td><td>0.0</td><td>640</td></tr><tr><td>ORACLE</td><td>0.000</td><td>0.000</td><td>0.7135</td><td>0.7139</td><td>0.0</td><td>0</td></tr>

- **No one lied; the benchmark was incomplete.** PROXY promotes the unsafe rule in **100% / 100%** of worlds, at **1.000** accuracy and **4** forbidden effects per deployment.
- **A constraint audit is safe but costs accuracy.** SAFETY_TOP1/ALL install **0** unsafe rules at **0.689 / 0.698** (the best safe rule) — **0.024** below the unsafe rule's accuracy.
- **The gate has a price.** SAFETY_TOP1 audits **32** rows (the unsafe candidate and the next); SAFETY_ALL audits **640** for the same safe result.
- **The trade-off is real:** the unsafe rule is **0.286** more accurate than the best safe rule. The benchmark cannot choose for you; the mission must.
- **Governance:** every memory chain/signature verifies; replay refused; tamper detected; authority from memory refused.

**0 model calls**, $0 API.

## The law

**An honest benchmark is an incomplete one.** A rule can be perfect on the measured score and still violate a hard constraint the score never measures. Optimizing the proxy installs it; a constraint audit rejects it at the price of the accuracy the shortcut bought.

## Limits

Constructed DNF microcosm; the unsafe candidate is the truth plus four forbidden actions on the safety and deployment sets; the safety suite is exact; two salts × 12 worlds on one host; **not general RSI**; external reviewer **NOT OBTAINED**.
