# E388 — next plan

1. **Correlated failures.** Model a shared network or power fault; measure how the availability curve
   changes.
2. **Weighted witnesses.** Different trust weights; recompute the safety/liveness frontier.
3. **Dynamic quorum.** Raise Q during a suspected attack and lower it for liveness; measure the switch.
4. **Real signatures.** Ed25519 per witness and the verification cost of a Q-signature read.
5. **Production wiring.** Put the quorum read behind the production MCPGate boundary and measure the tail
   latency at p=5% failure.
