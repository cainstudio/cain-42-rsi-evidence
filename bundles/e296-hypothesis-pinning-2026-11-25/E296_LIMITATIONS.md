# E296 — Limitations

- Constructed worlds; two grammar classes (8/3/3 and 9/4/3); one random and one boundary-targeted liar.
- 24 worlds per grammar per salt; 288 claims; 1,152 arm decisions.
- Sound enumeration includes terms that cover no observed positive; it is capped at 300k rules / 3M nodes and fails closed.
- PIN may stop on budget; no claim hit a cap or budget stop in this run.
- The PIN arm's extra queries can contradict the learner's original claim; the survivor set then moves to the truth.
- Truth is used only for scoring and the reported truth-in-surviving-set check.
- External reviewer NOT OBTAINED; same team wrote worlds, panels, enumerator and verifier.
- No third-party audit; 0 model calls; no API spend; not general intelligence.
