# E372-N — next plan

1. **Rollback.** A false revocation should be re-read before it is committed; measure a two-phase toggle.
2. **Correlated noise.** Replace independent reads with a shared channel (E366/E368).
3. **Adaptive read count.** Read three only when the first read is near a boundary.
4. **Regional change.** A region change is not a row change; stratify E (E350).
5. **Live boundary.** Put the noisy lease behind the production MCPGate interceptor with single-use permits.
