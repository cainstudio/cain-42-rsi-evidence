# E302 — Limitations

- Constructed DNF worlds; two grammars (8/3/3 and 9/4/3); 12 worlds per grammar per salt.
- 288 primary claims and 384 stress claims; 1,536 arm decisions.
- DUAL's positive result assumes P2 contains at most one Byzantine oracle; H4/H5 test violations of that assumption.
- Liars are hash-selected, boundary-targeted or a different DNF rule; this is not an optimal adversary.
- The anchor arm is a reference with a truthful oracle by construction, not a deployment claim.
- Sound enumeration is capped at 300k rules / 3M nodes; an empty cover is terminal and counts as fail-closed.
- Truth is used only for scoring; the learner never sees it.
- External reviewer NOT OBTAINED; same team wrote worlds, panels, learner, policies and verifier.
- No third-party audit; 0 model calls; no API spend; one host; not general intelligence.
