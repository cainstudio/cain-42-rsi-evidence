# E363-L — next plan

1. **Lease under noise.** Repeat with a flaky check (E340–E349) and measure the false-revocation rate.
2. **Adaptive lease.** Sample more rows when the check is near a boundary, fewer when it is stable.
3. **Hidden order.** Commit to a hidden permutation per mission and measure the mean latency against a
   strategic second drift.
4. **Regional second drift.** A region change is not a row change; stratify the lease (E350).
5. **Live boundary.** Put the use gate and the lease check behind the production MCPGate interceptor
   with single-use permits (E343-G/E345-R).
