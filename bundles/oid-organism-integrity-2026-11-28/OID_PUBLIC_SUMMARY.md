# OID — Organism Integrity Docket

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL

The newest 8 sealed bundles were copied to fresh temporary directories and each
bundle's **own standalone verifier** was run with `python3 -I`. A second copy had one byte
flipped and the verifier was run again; every tampered copy was rejected.

- bundles re-verified: **8/8**
- Merkle root vs the signed seal: **8/8**
- tamper rejected: **8/8**
- verdict: **ORGANISM_INTEGRITY_DOCKET_VERIFIED**

This is record-level reproduction with each bundle's own verifier, not an independent
reimplementation. The studies are constructed microcosms; there is no external reviewer and
no third-party audit. Not general RSI, not AGI.
