# E330 — Next plan

1. Wire the contract into the live heartbeat writer: each feed carries its chain and digest, and
   the collector refuses to publish an unattested state.
2. Add a visitor-side browser verifier that recomputes the chain and cross-source equality from
   the public endpoints, without trusting the page.
3. Move the independent sources to separate systems (cluster, evidence store, seal index, claim
   ledger) so the cross-source check is not modelled from one host.
4. Commission an external reviewer; H8 remains BLOCKED until one exists.
