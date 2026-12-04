# E323 — Limitations

- Scope is the current E3xx claim line; legacy E1xx/E2xx claims are not audited.
- Record-level: the attestation is a signed measurement at generated_at, not a live re-fetch; a live re-check script is separate.
- The newest six bundles are sampled for re-verification, not all of them.
- Index/catalog/IP/verifier flags are attested booleans; the offline verifier re-checks their arithmetic and the injected defects.
- One ordering defect (E306 below E307) is reported, not silently fixed.
- No third-party audit; external reviewer NOT OBTAINED; no model calls.
