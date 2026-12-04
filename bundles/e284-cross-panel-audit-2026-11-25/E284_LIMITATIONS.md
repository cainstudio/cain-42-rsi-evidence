# E284 — Limitations

- Constructed exact-length DNF; not an external benchmark.
- Same team wrote worlds, panels, learner and verifier.
- Hash-selected colluders; not an optimal adversary.
- Oracle E is honest by construction; a real deployment needs an outside verifier.
- cross_audit costs 2.66x the single-panel labels.
- The all-arm H5 gate includes the deliberately unsafe cross_no_audit control; it fails, while audited arms have 0 false accepts.
- No external reviewer; no third-party audit.
