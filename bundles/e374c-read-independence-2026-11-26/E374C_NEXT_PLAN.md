# E374-C — next plan

1. **Noise below 5%.** Re-run at 1% and 2% to find where independent three-read majority stops being enough over 60 uses.
2. **A fallible second source.** Replace the clean source with an independent 1% source and measure the conflict rate.
3. **Tie policy.** A tie between two sources should trigger a third source, not silently do nothing.
4. **Correlated multi-channel.** More than one shared channel, and a shared channel that changes over time.
5. **Live boundary.** Put the two-source read behind the production MCPGate interceptor with single-use permits.
