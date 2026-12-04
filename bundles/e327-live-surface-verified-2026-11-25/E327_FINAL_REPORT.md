# E327 — Final report: live surface verification

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict: LIVE_SURFACE_VERIFIED.** Every current E3xx claim was fetched from all four public surfaces and compared
to the signed local artifacts.

## Measured

- **168/168** page and snapshot requests returned HTTP 200 and matched: snapshots and
  HF pages byte-identical; the three sites compared on the served `<main>` body (the gateway injects a
  nav/header).
- **21** claims, seal parity confirmed from the live snapshots.
- **All three homepages** serve every claim's top block, ordered newest-first within each contiguous run.
- **4/4** injected defects detected (drop page, content mismatch,
  missing block, order inversion).

## Remediation

The first live run (E326, before the namespace moved) found the Hugging Face Space returning 404 for every
E3xx page: the Space had only received `index.html` from the seal publisher. `scripts/evolution326/upload_hf.py`
uploaded the pages, snapshots, tamper files and shared ledgers; E327 is the post-fix verification. D4 records
that a first E327 report was discarded because the injection tests mutated the shared homes dict; the verdict
was unaffected and the evidence is re-run clean.

## Hypotheses

| Hypothesis | Verdict |
|---|---|
| H1_http_200 | **SUPPORTED** |
| H2_content_identity | **SUPPORTED** |
| H3_seal_parity | **SUPPORTED** |
| H4_blocks_present | **SUPPORTED** |
| H5_canonical_order | **SUPPORTED** |
| H6_injected_defects | **SUPPORTED** |
| H7_external_review | **BLOCKED** |

## Limits

- live HTTP check at generated_at; concurrent publishes can change the surface after it
- three sites are compared on the <main> body because the gateway injects a nav/header; snapshots and HF pages are byte-compared
- current E3xx claims only
- no third-party audit; external reviewer NOT OBTAINED
