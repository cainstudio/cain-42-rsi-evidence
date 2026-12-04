# E385 — next plan

1. **Live anchor.** Wire the read path to the PBFT/QaaS anchor and measure the read-time verification
   cost of anchor-before-serve versus the anchored prefix.
2. **Merkle inclusion proofs.** A proof per record against the anchored root, so a reader can verify a
   record without fetching the chain; measure the proof size and verify cost.
3. **Adaptive interval.** A budget-driven A that anchors more often under load; measure the window and
   the freshness cost.
4. **Witness network.** An external witness cosignature on the anchor so a lagging or equivocating anchor
   operator is detectable.
5. **Production wiring.** Put the anchored-prefix check behind the production MCPGate boundary and measure
   the tail latency of a verified memory read.
