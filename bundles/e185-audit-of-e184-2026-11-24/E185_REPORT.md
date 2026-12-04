# E185 — audit of the E184 and public "E180 multigeneration" claims
AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL. Exploratory, not preregistered; same team; no external review.

## E184: the two-step gain survives a stricter count, but smaller than published
- Published: pooled 38/0 then 23/0 on "144 fresh sealed tasks". 62 of 144 behave identically to a development task (50 are the same program), and a solution counted if it matched 3 examples.
- Strict count (65 distinct tasks not in development, solution must match the hidden program on 200 unseen inputs): solved 6 -> 14 -> 28 -> 33 -> 34 of 65. Steps: G1 8/0 p=0.0039; G2 14/0 p=6.1e-5; G3 6/1 p=0.0625; G4 1/0 p=0.5.
- Promotion was selected on the sealed tasks. Re-running with no gate gives identical counts, so this did not create the gain; it does make E184's promotion evidence not independent.
- The published "2x compute" control enumerates only 156 programs, so doubling its budget changes nothing. A frozen depth-4 search (24,000 candidates per task) solves 20 of 65 under the strict count; G4 solves 34. By replication: 4 vs 12, 7 vs 16, 9 vs 6. The frozen search wins in replication 3, so superiority to more search is not uniform.
- Zero "parent-only" results are largely structural: a child library contains its parent's. The three replications share the same four planted concepts and are not independent domains.
- OMEGA-000000133 and OMEGA-000000134 are DENIED, not seals of approval: the public-source guard failed because engine source was in the bundles. The source files are withdrawn from the served bundles; original manifests are unchanged and their checks of those files now fail by design.

## "E180 multigeneration" (not the preregistered E180 chain)
- 32 of 100 sealed signatures also appear in development; all 24 generator motifs are handed to the learner as development tasks. 69 distinct targets.
- Its fresh-salt replication recorded replicated_ok = false. Homepages said "fresh-salt replicated"; corrected. Track B is negative (G4 - G0 = -0.187 in replication).

## Limits
Post-hoc filters; n is small (65); deterministic constructed string domain; the auditor is the same organisation. E186 (separate session) tests compounding with development-only promotion and matched controls.
