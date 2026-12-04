# E310 — Final report: the fallible auditor

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: FALLIBLE_AUDITOR_SUPPORTED.** E306's certificate theorem is not intrinsic to a
certificate: it is a statement about the **auditor**. E310 fixes the identification and the
certificate, varies only the verifier, and finds a clean boundary:

- one independent audit panel with at most one liar keeps the result (**0** false accepts);
- a second panel that **shares the identifier's corruption** confirms the wrong rule
  **24/24** times — the certificate cannot save a captured auditor;
- a **2-of-3 quorum of audit panels** removes the correlated failure: **0** false accepts and
  **23/23** honest certificates accepted;
- an **adaptive auditor that has seen the certificate** can deny it (**47/**
  47 refusals) but cannot forge it (**0** false accepts).

## Headline numbers

| quantity | value |
|---|---|
| runs (2 salts x 2 grammars x 6 worlds x 2 identification panels) | 48 |
| arm decisions | 384 |
| certificates | 47 |
| captured certificates (wrong answer) | 24 |
| wrong accepts: unverified belief (PIN) | 24 |
| wrong accepts: truthful audit (TRUTH) | 0 |
| wrong accepts: independent audit, no liar / one liar | 0 / 0 |
| **wrong accepts: auditor sharing the identifier's lie** | **24** |
| **wrong accepts: 2-of-3 audit quorum** | **0** |
| wrong accepts: adaptive certificate-targeting auditor | 0 |
| refusals: adaptive certificate-targeting auditor | 47/47 |
| wrong accepts / refusals: independent two-liar auditor | 0 / 47 |
| mean certificate rows | 17.2 |
| mean checks: single audit / quorum | 17.2 / 51.5 |

## Cell table (primary salt)

| grammar \| identification panel | accepted | mean cert rows | shared wrong | one-liar wrong | quorum wrong | targeted wrong |
|---|---|---|---|---|---|---|
| A|honest3 | 6/6 | 14.5 | 0 | 0 | 0 | 0 |
| A|two_decoy3 | 6/6 | 15.5 | 6 | 0 | 0 | 0 |
| B|honest3 | 6/6 | 20.8 | 0 | 0 | 0 | 0 |
| B|two_decoy3 | 6/6 | 20.0 | 6 | 0 | 0 | 0 |

## Hypotheses

| Hypothesis | Verdict |
|---|---|
| H1_truthful_audit_sound | **SUPPORTED** |
| H2_independent_audit_sound | **SUPPORTED** |
| H3_correlated_auditor_forges | **SUPPORTED** |
| H4_quorum_restores_soundness | **SUPPORTED** |
| H5_targeted_auditor_denies_not_forges | **SUPPORTED** |
| H6_independent_two_liar_audit | **DESCRIPTIVE** |
| H7_replication | **SUPPORTED** |
| H8_external_review | **BLOCKED** |

## What the run shows

1. **Soundness belongs to the auditor, not the certificate.** The same certificate is sound
   under a truthful audit, sound under an independent audit with one liar, and forged
   **24/24** when the auditor shares the identifier's lie.
2. **A quorum of auditors restores it.** Two truthful panels outvote one captured panel:
   **0** false accepts, and the quorum still accepts every honest certificate it saw.
3. **Denial is the adaptive attacker's only power.** An auditor that flips exactly the
   certificate rows refuses **47/47** certificates and forges
   **0**. The certificate is not forgeable by targeting; it is deniable.
4. **A lying auditor costs liveness even when it cannot forge.** An independent two-liar
   auditor forged **0** but refused **47/47** certificates, because
   its own wrong rule rarely agrees with the certificate. Verification is not free.
5. **Liveness remains the front end's weak point.** One honest grammar-B run failed closed at
   the 100-label budget, inherited from E306; it is not an auditor effect.

## Evidence

Signed bundle `e310-fallible-auditor-2026-11-25` · standalone verifier
`verify_e310_offline.py` · tamper suite · SHA-256 claim chain over all 48 rows · OMEGA seal.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
