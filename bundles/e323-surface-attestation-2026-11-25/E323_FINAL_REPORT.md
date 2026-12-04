# E323 — Final report: surface integrity attestation

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict: DEFECTS_FOUND.** The audit checked every claim in the current E3xx line against all public
surfaces. Everything passed except one real ordering defect.

## What was attested

- **Completeness:** 17/17 claims have their page on cainstudio, mcpgate, clawx and the HF
  Space, their snapshot, and a top block on all four homepages under the pinned mark.
- **Seal parity:** 17/17 claim seals equal their snapshot seals and the seal index says ALLOWED.
- **Signed index / catalog:** the index is byte-identical on cainstudio and mcpgate; the catalog pins
  298/298 signed files.
- **IP guard:** 0 exposed implementation files.
- **Bundle re-verification:** 6/6 sampled E3xx bundles pass their own
  verifier from clean copies.
- **Injected defects:** 6/6 detected (drop page, drop block, drop
  under-mark, bad seal, swapped order, wrong snapshot seal).

## The defect

**One ordering inversion, on all four homepages:** E306 (snapshot 18:52:28Z, seal 270) sits **below**
E307 (snapshot 18:49:55Z, seal 268). The top stack is supposed to be newest-first; E306 is newer and
sealed later, yet appears lower. Positions: cainstudio 26,973 vs 25,894; mcpgate 15,857 vs 14,778;
clawx 15,833 vs 14,754; HF 15,833 vs 14,754. Nothing else failed.

Remediation is a deterministic top-stack normalizer: sort the blocks by their snapshot `generated_at`
(ties by seal number) under the pinned mark. That is the next plan; this study does not silently fix the
surface it measured.

## Hypotheses

| Hypothesis | Verdict |
|---|---|
| H1_completeness | **SUPPORTED** |
| H2_seal_parity | **SUPPORTED** |
| H3_top_order | **NOT_SUPPORTED** |
| H4_index_catalog | **SUPPORTED** |
| H5_ip_guard | **SUPPORTED** |
| H6_bundle_reverify | **SUPPORTED** |
| H7_injected_defects | **SUPPORTED** |
| H8_external_review | **BLOCKED** |

## Limits

- scope is the current E3xx claim line; legacy E1xx/E2xx claims are not audited here
- record-level: the attestation is a signed measurement of the filesystem at generated_at, not a live re-fetch
- bundle re-verification samples the newest six E3xx bundles, not all of them
- the index/catalog/IP/verifier flags are attested booleans; the published verifier re-checks their arithmetic and the injected defects
- no third-party audit; external reviewer NOT OBTAINED; no model calls
