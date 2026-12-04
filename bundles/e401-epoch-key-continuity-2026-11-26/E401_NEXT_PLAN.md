# E401 — next plan

1. **Rotation on compromise.** A leaked key triggers an emergency rotation; measure the window.
2. **Distributed revocation.** A revocation service (or the PBFT quorum) so the old key is refused everywhere.
3. **Key transparency.** A public log of epoch keys and transitions (like a transparency log).
4. **Reader pinning.** A reader pins the initial key and follows transitions; measure onboarding.
5. **Production wiring.** Put the transition check behind the production MCPGate boundary.
