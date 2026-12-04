# E382 — next plan

1. **Wire the anchor.** Give the shared memory a real independent head: the live PBFT/QaaS anchor
   (E357-A/E362-B) or a Sigstore/Rekor entry, and measure the read-time verification cost.
2. **Witness network.** An external witness cosignature on the head makes global equivocation detectable
   even against the anchor operator; model the witness quorum.
3. **Multi-host store.** A replicated store with per-host heads; measure split-brain and rewind under
   partition.
4. **Read-time proofs.** A Merkle inclusion proof per record so a reader can verify a record against an
   anchored root without fetching the chain.
5. **Production wiring.** Put the anchored head check behind the production MCPGate boundary and measure
   the tail latency of a verified memory read.
