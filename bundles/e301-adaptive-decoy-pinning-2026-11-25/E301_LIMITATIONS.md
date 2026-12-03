# E301 — Limitations

- **The verdict is NOT_SUPPORTED.** The 95% liveness gate failed (196/288, 68.1%).
  The cause is a cold-start enumeration cap, not a false accept: 0 wrong rules were accepted.
- Constructed exact-length DNF worlds; three grammars (8/3/3, 9/4/3, 10/3/3).
- The decoy-preserving liar is a designed adversary (it differs from the truth by one literal),
  not an optimal adversary.
- 12 worlds per grammar per panel per salt; 864 claims; 288 world-panel units.
- Sound enumeration is capped at 300k rules / 3M nodes and fails closed. At 9/4/3 the first
  enumeration after 20 seed labels exceeds the cap; every arm, including honest, is affected.
- Truth-in-set is only informative when enumeration is not truncated; A+C report 192/192, and
  the overall 232/288 must not be read as an unsoundness.
- The external anchor is truthful by construction. Without an outside verifier, a 2-2 tie can
  only be abstained on, not resolved.
- External reviewer NOT OBTAINED; same team wrote worlds, adversary, learner and verifier.
- No third-party audit; 0 model calls; no API spend; not general intelligence.
