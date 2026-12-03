# E233 — Governance integration audit

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Verified controls
- OMEGA SEAL: issue/verify/redeem with numbered seals, Ed25519, single-use redemption, expiry, fail-closed failures (`platform-gateway/cain_omega_seal.py`).
- Publication sealing: every published RSI bundle is re-verified by its own verifier and the IP guard before a seal is issued; denied seals remain recorded.
- MCPGate: default-deny boundary and tests exist for hosted decisions.

## Gaps found
1. **E231/E232 compute did not execute through MCPGate.** They were local deterministic read-only experiments with no external tools. Only publication was OMEGA-sealed. No claim is made that the experiments were MCPGate-governed.
2. **No unified research runner.** There is no single path that binds experiment identity, authority, resource budget, execution receipt, evidence and status.
3. **No independent evaluator service.** Verification is same-team and record-level; external review is BLOCKED.
4. **No production change was made.** No billing, customer, credential or deployment action was taken.

## Required integration work
- Route every consequential research action through an authenticated, scoped, single-use MCPGate permit.
- Record the permit and execution receipt in the experiment lineage.
- Make the evidence builder refuse to publish without a valid execution receipt.
- Keep revocation/rollback tested; do not claim immediate revocation without a drill.
- Separate candidate generation from promotion; no self-promotion.

**Disposition: governance PARTIAL.** The controls exist; the research runtime is not yet bound to them.
