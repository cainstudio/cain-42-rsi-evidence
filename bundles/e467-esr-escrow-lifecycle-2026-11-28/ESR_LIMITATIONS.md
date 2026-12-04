# ESR Limitations

- Constructed microcosm: forty 3-term DNF candidates over eleven boolean features; the endpoint is exact accuracy on all 2048 rows.
- Agents only see the rows they query; the study simulates query access, not a live oracle.
- Candidate support regions and inside/outside flip rates are designed, not discovered.
- The escrow is eight fixed 80-row sets; other escrow sizes and schedules are not tested.
- The confirmation schedule is one fixed 30/3/80 per generation; accumulation is a plain running mean.
- Two salts x 12 worlds on one host; the examiner is a program, not an independent human reviewer.
- 0 model calls; external reviewer NOT OBTAINED; no third-party audit; not general RSI.

- The auditor rebuilds the domain and the whole 12-generation campaign from the revealed salts,
  verifies every exported memory entry's SHA-256 link and Ed25519 signature against seed-derived
  public keys, and checks that each generation's agent claims and promotion match the derived
  scores. The salt-1 capability gap between STOP and CONFIRM_REUSE is 0.0198,
  just inside the 0.02 gate; the claim is 'no material capability difference', not superiority.
- The escrow is eight fixed 80-row sets. An organism that can mint fresh rows forever is not
  modelled; a finite row space is the point.
- The CONFIRM arm only makes claims for generations 0-7; the post-exhaustion policies are
  CONFIRM_STOP and CONFIRM_REUSE.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
