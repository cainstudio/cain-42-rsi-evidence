# E460-M Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**MEMORY_EVIDENCE_CONFORMANCE_SUPPORTED** — H1–H6 SUPPORTED.

8/8 verified; 344/344 checks; 8/8 seals;
0 source files; 0 entry-level authority grants in 12,000 fields;
1 summary boolean with opposite polarity (FMR); 24 declared model-call fields, max 0.

## Hypotheses

- **H1_clean_copy_verification**: SUPPORTED
- **H2_seal_and_merkle**: SUPPORTED
- **H3_engine_withheld**: SUPPORTED
- **H4_no_authority**: SUPPORTED
- **H5_no_model_calls**: SUPPORTED
- **H6_certificate**: SUPPORTED
- **H7_external_review**: BLOCKED

## Findings

- FMR's run report carries governance.grants_authority = true, which in FMR means the check passed (no entry grants authority), the opposite polarity of the per-entry field. It is a summary boolean, not an entry; the sealed bundle is not rewritten, and the report recommends renaming it to `no_authority_granted`.
- 3 of 8 manifests omit the `engine_withheld` flag although no bundle contains engine source; the report recommends setting it for uniformity.

## Evidence

- Bundle: <https://clawx.click/evidence/e460m-memory-conformance-2026-11-28/>
- Auditor: `verify_e460m_offline.py`
- Generated: 2026-11-28T13:56:41Z

## Limits

- Record-level conformance: each bundle's own auditor is run from a clean copy; the certificate verifier does not re-run the eight auditors.
- The eight bundles are a declared scope, not all published CAIN-42 evidence.
- The seal index is read at run time; a concurrent index overwrite would change the comparison and is disclosed if it occurs.
- No third-party auditor; self-generated study key (integrity, not identity).
- AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
