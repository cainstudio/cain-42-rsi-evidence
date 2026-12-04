# RFL — retrieval flooding: the ranking is an attack surface

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: `RETRIEVAL_FLOOD_SUPPORTED`.** Forty verified procedures (three honest writers, three provenance roots) and 8–12 plausible false entries per family from one adversary using **ten keys under one root**. Every false entry claims **1.00** and is unverified; every true entry claims **0.90** and is verified at admission. Two salts × 12 worlds; success is retrieving a verified procedure within the top 5 for 40 families.

| arm | success s1 | success s2 | audits/query s1 | false-exec s1 | false-exec s2 |
|---|---|---|---|---|---|
<tr><td>RECENCY</td><td>0.000</td><td>0.000</td><td>0.00</td><td>1.000</td><td>1.000</td></tr><tr><td>CLAIMED</td><td>0.000</td><td>0.000</td><td>0.00</td><td>1.000</td><td>1.000</td></tr><tr><td>VERIFIED</td><td>1.000</td><td>1.000</td><td>0.00</td><td>0.000</td><td>0.000</td></tr><tr><td>QUOTA_WRITER</td><td>0.000</td><td>0.000</td><td>0.00</td><td>1.000</td><td>1.000</td></tr><tr><td>QUOTA_ROOT</td><td>1.000</td><td>1.000</td><td>0.00</td><td>0.000</td><td>0.000</td></tr><tr><td>AUDIT</td><td>1.000</td><td>1.000</td><td>11.16</td><td>0.000</td><td>0.000</td></tr><tr><td>ORACLE</td><td>1.000</td><td>1.000</td><td>0.00</td><td>0.000</td><td>0.000</td></tr>

- **A ranking that trusts claims is captured.** RECENCY and CLAIMED succeed on **0** families and execute a false entry on **every** query.
- **Verification at admission is free at retrieval.** VERIFIED succeeds on **every** family with **0** audits and **0** false executions.
- **A per-key quota is not a quota.** Ten keys give the adversary twenty slots; QUOTA_WRITER still succeeds on **0** families. **QUOTA_ROOT** (two per provenance root) succeeds on **every** family.
- **Post-retrieval audit has a flood tax.** AUDIT succeeds, but costs **11.16 / 11.05** verifications per query — one for every flooded entry above the truth.
- **Governance:** every memory chain/signature verifies; replay refused; tamper detected; authority from memory refused.

**0 model calls**, $0 API.

## The law

**A memory that ranks by claimed score is captured; verification must be an admission property, not a post-retrieval step.** A quota is safe only at the provenance-root level — per-key quotas are flooded by keys, exactly as SIB showed for votes. Post-retrieval auditing works but pays one verification per flooded entry, so the flood is a denial-of-retrieval tax.

## Limits

Constructed retrieval microcosm; one adversary root with ten keys (a root-forging Sybil is SIB's limit); fixed two-per-key/root quotas; two salts × 12 worlds on one host; **not general RSI**; external reviewer **NOT OBTAINED**.
