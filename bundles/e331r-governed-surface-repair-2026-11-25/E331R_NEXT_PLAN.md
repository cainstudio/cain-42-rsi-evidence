# E331-R — Next plan

1. Run the repair loop against the live replicas behind a two-person approval gate, with the
   refusal set unchanged: signed evidence stays immutable.
2. Replace the 2-of-3 same-host consensus with replicas on separate hosts and separate
   administrative domains, so the oracle is not one filesystem.
3. Make the repair receipt a first-class OMEGA-sealed artifact: every applied repair carries its
   defect class, consensus source, before/after hashes and a re-verification certificate.
4. Add a held-out defect generator written by a different author and frozen before the run.
5. Commission an external reviewer; H8 remains BLOCKED until one exists.
