# E299 — Limitations

- Constructed DNF worlds; two grammars (8/3/3 and 9/4/3); 16 worlds per grammar per salt; 384 claims, 1,920 arm decisions.
- Liars are hash-selected (20% rows), boundary-targeted, or a different DNF rule; this is not an optimal adversary.
- The anchor is truthful by construction; a real deployment needs a verifier outside the panel (E282/E287/E291).
- A coherent lie is information-theoretically indistinguishable from an honest world: no label-only method can reject it.
- Sound enumeration is capped at 300k rules / 3M nodes and fails closed; the 100-label budget caused fail-closed runs even on benign labels (8/128 benign replication claims), which is why the strict verdict is NOT_SUPPORTED.
- A 20% incoherent corruption can occasionally be covered by another rule; PIN accepted such a rule in some cells.
- Truth is used only for scoring; the learner never sees it.
- External reviewer NOT OBTAINED; same team wrote worlds, panels, learner, anchor policy and verifier.
- No third-party audit; 0 model calls; no API spend; one host; not general intelligence.
