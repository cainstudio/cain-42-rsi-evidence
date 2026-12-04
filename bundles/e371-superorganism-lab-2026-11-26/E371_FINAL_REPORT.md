# E371 — Final report: The Superorganism Lab

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict: LAB_VERIFIED.** A public page that verifies the sealed doctrine v2 with the visitor's own
WebCrypto and illustrates the quorum arithmetic. It is an engineering verification, not a capability.

| asset | exists | SHA-256 |
|---|---|---|
| platform-gateway/frontend/superorganism-lab.html | True | `37b02c189e0a5802…` |
| platform-gateway/frontend/superorganism-lab.js | True | `29d6bb9b43061515…` |
| clawx-site/e370-snapshot.json | True | `c4d5194f0b5e3ec3…` |
| clawx-site/evidence/e370-superorganism-doctrine-v2-2026-11-26/E370_MANIFEST.json | True | `559f958135bd2657…` |

Node WebCrypto: **PASS** · page binds the sealed bundle: **True** ·
shown values match the snapshot: **True**.

## Hypotheses

| Hypothesis | Verdict | Detail |
|---|---|---|
| H1_assets_present | **SUPPORTED** | the lab page, its script, the snapshot and the sealed manifest exist |
| H2_webcrypto_verifies | **SUPPORTED** | Node WebCrypto verifies the E370 signature and the run-report hash |
| H3_page_binds_the_sealed_bundle | **SUPPORTED** | the page fetches the signed manifest and report from the sealed bundle |
| H4_values_match_the_snapshot | **SUPPORTED** | the page's 22/24, 2/24, 0/24 match the sealed E370 snapshot |
| H5_external_review | **BLOCKED** | external review NOT OBTAINED |

## What this does not show

The lab is an illustration and a record check, not a re-run of any study. The doctrine's limits hold:
constructed worlds, deterministic masks, no external reviewer. AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL
