# E325 — Final report: top-stack normalization and re-attestation

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict: TOP_STACK_NORMALIZED.** E323 found one ordering defect: E306 (18:52:28Z, seal 270) sat below E307
(18:49:55Z, seal 268) on all four homepages. E325 ships the deterministic normalizer and proves the fix.

## What was measured

- **The pair is fixed:** E306 precedes E307 on cainstudio, mcpgate, clawx and the HF Space.
- **Zero run inversions:** every contiguous evidence run is newest-first (ties by seal number).
- **Idempotent:** a second normalization changes no bytes.
- **Content preserved:** non-block content is unchanged (whitespace-collapsed comparison), and the three
  non-block layout sections (portal, full story) stay in place.
- **Injection repaired:** an artificial re-inversion of E306/E307 normalizes back to zero inversions.
- **Surface intact:** completeness and seal parity still hold; the signed index is identical; catalog and IP
  guard pass.

## Homes

| home | run inversions | E306 before E307 | idempotent | injection repaired | blocks |
|---|---|---|---|---|---|
| cainstudio | 0 | True | True | True | 81 |
| mcpgate | 0 | True | True | True | 81 |
| clawx | 0 | True | True | True | 81 |
| huggingface | 0 | True | True | True | 81 |

## The order criterion

The stack is not one contiguous list: three non-block layout sections split it into runs. The operative
invariant is **newest-first within each run**; moving blocks across the portal/full-story sections would
displace layout content. E323's global criterion counted blocks across those separators and is superseded
for that reason; the specific defect it found is fixed.

## Hypotheses

| Hypothesis | Verdict |
|---|---|
| H1_defect_confirmed | **SUPPORTED** |
| H2_pair_fixed | **SUPPORTED** |
| H3_zero_run_inversions | **SUPPORTED** |
| H4_idempotent | **SUPPORTED** |
| H5_content_preserved | **SUPPORTED** |
| H6_injection_repaired | **SUPPORTED** |
| H7_surface_intact | **SUPPORTED** |
| H8_external_review | **BLOCKED** |

## Limits

- the normalizer reorders blocks only within contiguous runs; three non-block layout sections split the stack
- cross-run global order remains different from a single global sort, by design
- the attestation properties are measured before E325's own block is published
- no third-party audit; external reviewer NOT OBTAINED; no model calls
