# MOD-1 — can a frontier model invent a primitive that raises sealed capability?

**Verdict: `DIAGNOSED_MODEL_PRIMITIVE_INVENTION_SUPPORTED`** · AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL

| salt | MODEL_PLUS | RANDOM_PLUS | DECLARED | model − random | model − declared |
|---|---|---|---|---|---|
| s1 | 0.7904 | 0.7737 | 0.7552 | +0.0167 | +0.0352 |
| s2 | 0.7960 | 0.7604 | 0.7535 | +0.0356 | +0.0425 |
| s3 | 0.7865 | 0.7641 | 0.7465 | +0.0224 | +0.0399 |
| s4 | 0.7912 | 0.7632 | 0.7422 | +0.0280 | +0.0490 |
| s5 | 0.8035 | 0.7664 | 0.7483 | +0.0371 | +0.0552 |
| s6 | 0.7951 | 0.7700 | 0.7509 | +0.0252 | +0.0443 |
| s7 | 0.8000 | 0.7617 | 0.7561 | +0.0383 | +0.0439 |
| s8 | 0.7934 | 0.7691 | 0.7587 | +0.0243 | +0.0347 |
| s9 | 0.7865 | 0.7667 | 0.7413 | +0.0197 | +0.0451 |
| s10 | 0.7856 | 0.7747 | 0.7595 | +0.0109 | +0.0260 |
| s11 | 0.7872 | 0.7610 | 0.7491 | +0.0263 | +0.0381 |
| s12 | 0.7922 | 0.7689 | 0.7674 | +0.0233 | +0.0248 |
| s13 | 0.7943 | 0.7615 | 0.7622 | +0.0328 | +0.0321 |
| s14 | 0.7818 | 0.7656 | 0.7691 | +0.0162 | +0.0127 |
| s15 | 0.8022 | 0.7886 | 0.7500 | +0.0136 | +0.0522 |
| b1 | 0.7595 | 0.7582 | 0.7431 | +0.0013 | +0.0165 |
| b2 | 0.7587 | 0.7834 | 0.7517 | -0.0247 | +0.0069 |

* diagnosed salts: model beats random on **15/15** (sign test p = 3.1e-05)
  and beats the declared grammar on **15/15** (p = 3.1e-05).
* blind ablation (diagnosis withheld): model beats random on **1/2**.

The gain is concentrated on `PARITY_MAJ`, the family whose depth-3 structure a single admitted primitive
collapses to depth 2. Exact solves did **not** increase; the measured effect is near-miss agreement.

Verify: `python3 -I verify_mod1_offline.py .` — exit 0 means every aggregate was recomputed from the rows.

AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL
