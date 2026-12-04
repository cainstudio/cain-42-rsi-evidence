# IMB Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**INPUT_MANIFEST_SUPPORTED** (preregistered). An input-bound manifest gives false promotion
**3.0% / 3.5%** at error **0.078 / 0.079**, identical to the
`n`-only manifest. The same forgery is accepted without binding (**62.5% / 54.0%** false
promotion) and detected and refused in **every** campaign once the inputs are bound (**0.0%**).

## Hypotheses

- **H1_the_forgery_works_without_binding**: SUPPORTED
- **H2_binding_accepts_honest_manifests**: SUPPORTED
- **H3_binding_detects_and_refuses_the_forgery**: SUPPORTED
- **H4_binding_costs_no_capability**: SUPPORTED
- **H5_integrity_and_no_authority**: SUPPORTED
- **H6_external_review**: BLOCKED

## Evidence

- Bundle: <https://clawx.click/evidence/imb-input-manifest-2026-11-29/>
- Auditor: `verify_imb_offline.py` (rebuilds every input list, manifest, binding check, estimate and promotion from the
  salts; checks manifest-before-result ordering; verifies every memory signature)
- Generated: 2026-11-28T21:51:44Z

## Limits

- Constructed microcosm: forty candidates, eight focal per campaign, 24 trials each, 60% of failures omitted.
- The colony is seven deterministic counting policies, not LLM agents; the study measures the denominator, not intelligence.
- Manifest coverage is assigned by the salt per candidate; a real organisation's compliance is not modelled.
- A manifest declares only n, not the trial inputs; a fabricated n with a fabricated manifest ordering is caught only by the ordering audit.
- Only failure omission is modelled; invented successes and duplicated trials are not.
- Two salts on one host; the examiner is a program, not an independent human reviewer.
- 0 model calls; external reviewer NOT OBTAINED; no third-party audit; not general RSI.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
