# E331 — Limitations

- Constructed exact-length DNF worlds; two grammars; the E306 identification/certificate
  engines and the E317 certificate generator are pinned by SHA-256.
- Captured families only. Sources are matched on salt, grammar and identification panel;
  cross-panel and cross-grammar transfer are **not** tested.
- Transfer is by **certificate index** (query order). No canonical cross-world certificate
  ordering exists; a real deployment would need one before a schedule could be reused.
- The ORACLE uses the target's coverage matrix. It is an upper bound, not a deployable
  policy.
- The pooled robust LP is conservative: it hedges against every row any source world
  exposed. A different pooling rule may behave differently (POOL_AVG is reported too).
- The schedule is a distribution over certificates; a verifier must be able to randomise
  accordingly.
- Thresholds were calibrated on E324's **published** row sets (disclosed); E331's salts and
  worlds are fresh. No E331 row was examined before the freeze.
- Preregistered verdict **NOT_SUPPORTED**: H3 (pooling) and H5 (nearest-source clause)
  failed. The core fragility result (H1, H2) holds on both salts; the failures are kept.
- 12 primary and 12 replication targets; 48 rows; one host;
  0 model calls; $0 API.
- External reviewer **NOT OBTAINED**; same team wrote worlds, certificates, schedules and
  verifier; no third-party audit; self-generated evidence key (integrity, not identity).
- **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL.**
