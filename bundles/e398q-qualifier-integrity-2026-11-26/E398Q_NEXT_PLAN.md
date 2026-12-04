# E398-Q — next plan

1. **Generator guard.** Run the qualifier scan in CI on every identity-generator change so a stale variant cannot return.
2. **Signed-surface test.** Add the qualifier check to the public-surface verifier for all three sites and HF.
3. **Evidence hash pin.** Publish the evidence-hash manifest separately and re-check it on a quiet interval.
4. **Qualifier as code.** Keep the canonical string in one module imported by every generator.
5. **External review.** Hand the docket and the changed-file hashes to an outside reviewer.
