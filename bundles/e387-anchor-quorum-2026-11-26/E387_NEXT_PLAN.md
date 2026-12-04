# E387 — next plan

1. **Real witness keys.** Replace the modelled signatures with Ed25519 keys held by independent parties and
   measure the verification cost per read.
2. **Membership changes.** Rotate or add a witness; measure the quorum and the membership proof.
3. **Partition.** A witness unreachable during a read; measure liveness vs the quorum size.
4. **Same-operator quorum.** Model a quorum of representatives of one operator and show it collapses to a
   single anchor.
5. **Production wiring.** Put the witness-quorum check behind the production MCPGate boundary and measure
   the tail latency of a Q-signature read.
