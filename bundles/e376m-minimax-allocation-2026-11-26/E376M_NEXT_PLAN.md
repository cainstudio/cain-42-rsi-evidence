# E376-M — next plan

1. **Prior with an adversary who cannot choose.** Model a threat that is restricted to a known subset
   and measure the optimal skew (the prior-informed allocation).
2. **Varying fan-in.** A per-use used set; the allocation must adapt to the current U.
3. **Noisy reads.** A flaky read of the checked rows; the rotation bound becomes a sampling rate.
4. **Two-row and regional drift.** A change spanning two rows is caught by either; measure the union.
5. **Production wiring.** Put the rotation over U behind the production MCPGate boundary and measure
   the tail latency of a 32-row check per action.
