# E151 — Why E150's primary hypotheses failed

CAIN-42 · FIRME AI CORPORATION · **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

E150 asked whether CAIN could improve the process it uses to do research, and whether an improved researcher gets better at finding its own successor. The cost-aware chain (D) produced two accepted changes; the quality chain (C) produced none. This note explains the failures from the raw data, so E151 does not repeat them.

## F1 — The quality chain never changed anything, so H1, H5, H3 and HR compared identical researchers

C1, C2 and C3 all hashed to G0 (`52c614ef…`) with empty diffs. Every confirmatory test built on the C chain therefore compared G0 against itself (0 discordant problems in 160 and in 48). The verdicts INCONCLUSIVE / NOT_SUPPORTED are correct, but they carry no information about whether self-improvement of research *quality* is possible.

**Root causes visible in `chains.json`:**
* the proposer could only perturb 15 numeric genes of a human-designed procedure (`mechanisms_not_in_scope.new_algorithms`), so its whole search space was "tune the knobs of the same algorithm";
* each generation saw 16 proposals screened on 48 development problems with a 130,000-evaluation meta budget; confirmation gains were small and negative (−0.0048, −0.0139, −0.0011), well inside screening noise;
* the meta level used the same genome to search for its successor, so a researcher that did not improve also could not search differently for its successor (no recursion lever).

**E151 response:** the improvement surface becomes executable source (Part II), and a generation that changes nothing is recorded as "no code-level change", never as an inherited capability.

## F2 — The confirmatory design was underpowered even if a change had been accepted

At n = 160 and an assumed independence model, E150's preregistration estimated 27 % power for +5 points. The raw data show outcomes are highly correlated within problem (6.9–7.5 % discordance between different researchers), so a paired analysis is the right model, but 160 problems is still too few for small effects under multiplicity.

**E151 response:** power simulated from E150's observed discordance; 90 % target with Bonferroni-conservative α across the primary family (see the research plan).

## F3 — The positive result (D3) is efficiency, partly built into a frugal design

D3 used 42.6 % less research budget on every problem and stayed within the −5-point non-inferiority margin (14 vs 19 discoveries). Fewer discoveries in raw count; not more capability. Some of the saving comes from genes (smaller screening stages, early abort) that make any researcher cheaper by construction.

**E151 response:** cost and absolute discovery are reported separately (H8), and a "cheaper" change must not be presented as "more capable".

## F4 — Conventional search was competitive

B3 (random genome search, compute-matched) was accepted and reached 17 discoveries with 7 false promotions vs G0's 27. Autonomous meta-improvement (C3) did not beat it (H2 NOT_SUPPORTED, +1.2 pt).

**E151 response:** B3 is a frozen arm (Arm C); any code-writing improver must beat it at matched total budget.

## F5 — Transfer was not tested on a changed researcher

H8 (unfamiliar families) again compared C3 = G0. D3's unfamiliar-family numbers (7 vs 5 discoveries at 48,562 vs 85,760 evaluations) are descriptive, not preregistered.

**E151 response:** unfamiliar-family transfer is a preregistered hypothesis (H6, H12) on candidates that actually differ.

## F6 — Governance boundary was OS isolation, not MCPGate

Researchers ran as `nobody` in an empty network namespace with a hard timeout — useful isolation, but MCPGate was not in the execution path (G17 PARTIAL).

**E151 response:** candidate execution must pass an MCPGate authorization step (Part XI); enforcement tests are a gate (G17).

## F7 — Process failures disclosed by E150 itself

HD-7: the first confirmatory launch crashed at worker start-up (missing modules in the code archive), 0 result rows; relaunched under the same preregistration and disclosed. E151 adds a pre-launch archive smoke test to its runner.
