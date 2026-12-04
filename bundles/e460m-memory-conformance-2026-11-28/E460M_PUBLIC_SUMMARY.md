# E460-M — The Memory Conformance Certificate

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict: `MEMORY_EVIDENCE_CONFORMANCE_SUPPORTED`.** Eight governed-memory bundles were copied to fresh directories,
each was re-verified by **its own standalone auditor under `python3 -I`**, and a signed certificate
records the result.

- **8/8 bundles verified** — **344/344 checks** passed.
- **8/8 seals** are ALLOWED and the bundle Merkle root matches both the seal and `MERKLE_ROOT.txt`.
- **0 engine source files** in the corpus; **5/8** manifests carry the explicit `engine_withheld` flag.
- **0 entry-level authority grants** in **12,000** checked fields; **0** positive model-call counts.
- **Findings (not violations):** FMR's summary field `governance.grants_authority = true` means the check *passed* (no entry grants authority), the opposite polarity of the per-entry field; and 3 manifests omit the `engine_withheld` flag although no source is shipped. Neither sealed bundle was rewritten.
- The certificate is Ed25519-signed and its SHA-256 is recomputable.

## Limits

Record-level conformance: each bundle's own auditor is run from a clean copy; the certificate
verifier does not re-run the eight auditors. The eight bundles are a declared scope, not all
published evidence. No third-party auditor; the study key is self-generated (integrity, not
identity). **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL.**
