# E354-P — Limitations

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

- Constructed exact-length DNF worlds; E306/E334 and production paths are pinned by SHA-256.
- Two OS processes on one host share SQLite; not multi-host or a network boundary.
- The three keys (two approvers + policy admin) are study-generated Ed25519 keys; real identity/KMS is not solved.
- The policy admin separates roles in code; it does not stop a human who controls all three keys.
- The v2 entry formula binds policy_hash for new entries; the v1 formula is preserved for entries without a policy.
- One host; 0 model calls; external reviewer NOT OBTAINED; no third-party audit.
- The policy admin separates roles in code; it does not stop a human who controls all three keys.
- The v2 formula binds new entries; old v1 entries are preserved and verified with the original formula.
- No third-party audit, no independent reproduction, no external reviewer.

AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL
