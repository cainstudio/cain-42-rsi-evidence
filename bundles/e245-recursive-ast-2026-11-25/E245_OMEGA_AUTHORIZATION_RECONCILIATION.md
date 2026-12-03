# E245 — OMEGA Seal Authenticity & Authorization-State Reconciliation

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Entity:** FIRME AI CORPORATION  
**Inspected Code:** `clawx-site/evidence/omega-publication-seals/verify_omega_seal.py`  
**Inspected Seal Record:** `clawx-site/evidence/omega-publication-seals/seals/e243-breakthrough-2026-11-25.json` (`OMEGA-000000184`)

## Explicit Separation of the 8 Cryptographic & Authorization Properties

| # | Property | Measured State for `OMEGA-000000184` | Forensic Basis |
|---|---|---|---|
| 1 | **Cryptographic signature authenticity** | **VALID (`authentic YES`)** | Ed25519 signature (`signature_b64`) verified over domain-separated canonical body `cain42.omega-seal.v1\x1fSHA256(canon(body))` (`verify_omega_seal.py:61-62`). |
| 2 | **Pinned-key trust** | **TRUSTED ISSUER KEY (SELF-HOSTED)** | `key_id = 8fcdf85b4a675f0e` matched `pinned-keys.json`. This proves issuer-key consistency and integrity — NOT third-party CA attestation (`scope_note`). |
| 3 | **Merkle-root integrity** | **EXACT MATCH** | `action.path` binds Merkle root `92e8c55ffeb588b54d058cae65c9994d6d52d391163c83f23e76b812980cc9e3`, matching `verify_e243_offline.py` bit-for-bit. |
| 4 | **Authorization validity at signing time** | **VALID (`ALLOWED`, `authorizes: true`)** | At `issued_at = 2026-11-25T02:25:21Z`, all enforcing stages (`manifest`, `verifier`, `ip_guard`) returned `allow`. |
| 5 | **Authorization expiration** | **EXPIRED (`2026-11-25T02:25:51Z`)** | Single-use live redemption TTL is strictly 30 seconds (`single_use: true`). |
| 6 | **Authorization validity at verification time** | **NOT CURRENTLY AUTHORIZED (`EXPIRED_AUTHENTIC`)** | `now >= expires_at` (`verify_omega_seal.py:73-74`). Cannot be redeemed for any new action or re-publication. |
| 7 | **Publication authorization** | **HISTORICAL ONLY (VALID FOR E243 AT 02:25Z)** | Authorized E243's publication at issuance; E245 obtains its own fresh OMEGA seal via `scripts/omega_seal/seal_publications.py` after passing all stages. |
| 8 | **Impact of expiration on evidence validity** | **NO LOSS OF EVIDENCE INTEGRITY** | Expiration ends *live action-redemption authority*; it does NOT invalidate the signed historical Merkle root or offline verification of the E243 bundle. |

**Discipline Enforced:** E245 never describes an `EXPIRED_AUTHENTIC` seal as currently redeemable, never renews or forges an expired seal, and obtains a brand-new numbered OMEGA seal for E245.
