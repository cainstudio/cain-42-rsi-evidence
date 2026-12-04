# E368-X — The exception layer: recover out-of-class drift and price the audit

**Verdict: NOT_SUPPORTED_EXCEPTION_RECOVERY** · AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL

The detector reports the changed row, so an **exception model** (old rule R0 + the changed rows) represents a one-row out-of-class drift exactly. The question is what it costs to certify that model.

| strategy | cost | what it buys |
|---|---|---|
| FULL_COMPLEMENT | **255 labels once** | sound for the exception model; recovers 24/24 |
| BASE_CERT | **6.54 labels** | cheap, but **blind** to a later change outside the certificate: **50/50** wrong uses |
| SAMPLE_64 | 64 labels | probabilistic; not a certificate |
| LEASE_32 | **32 labels/use** | bounds a later change to **7** wrong uses (mean 3.08); then exact |
| LEASE_COMPLEMENT | **32 labels/use** | bounds it to **7** (mean 3.17); then exact |

**Verdict is negative only because H5 missed its pre-registered 5% clause by one instance:** the base certificate averaged 6.54 labels (2.8% of 255) but one instance had a 19-row certificate (7.5%), so primary passed 11/12 (replication 12/12). H1–H4 and H6 are **SUPPORTED**. The price table is the finding: **pay once (255) for a sound complement audit, or pay 32 per use for a rotating lease; the cheap base certificate cannot certify an exception model.**
