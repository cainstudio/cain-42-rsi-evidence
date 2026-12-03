# GMA Limitations

- **Record-level.** The certificate executes each bundle's own auditor; it does not re-run the study,
  re-derive the salts or re-measure anything.
- **Same team.** The studies, their auditors and this certificate were written by the same team.
  This is not an independent review and not a third-party audit.
- **Negatives are preserved.** A `NOT_SUPPORTED` verdict is included and labelled; it is not a
  certificate failure and it is not hidden.
- **Seal semantics.** A seal certifies re-verification at sealing time, not the truth of a claim.
- **One administrative domain.** No external witness, no second operator.
- **Integrity, not truth.** The certificate binds what was published; it does not establish that the
  published claims hold in the world.
