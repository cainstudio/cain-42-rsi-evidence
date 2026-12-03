# CROWN Ω — measured bottleneck (meta-level RSI)

Evidence: `artifacts/crown/CROWN_KNOWLEDGE_GRAPH_v0.json` (13 sealed studies; every finding quoted from its snapshot).

## Why second-order effects have not compounded — three causes, ranked

1. **Headroom is exhausted before the higher-order effect can be measured.** IOP-2 meta-2 reaches 1.00 coverage, ORG-1 G3 finds no dev gap, ORG-2 RSI-3 is NOT_TESTABLE, CLW salt 1 hits a ceiling. The only replicated improver-of-the-improver gain (E172, +0.067) started from a deliberately weaker process. *The experiments are built so the object level saturates in ≤2 generations; a third-order effect is then unmeasurable, not absent.* This is a design defect in CAIN's research strategy.
2. **The improver searches a finite, operator-declared space.** IOP-2's meta-operator appends from a fixed ladder; PRS-1's random-generalisation control (54/51) matches or beats every structured procedure (52/50). Once the ladder is used up there is nothing to compound, and "better structure" adds no measurable value over "more candidates".
3. **The promotion signal cannot tell a better improver from a lucky one.** SEL-1: no rule change gave +0.10 on both salts; E423-R: winner does not reproduce; E443-M: a sharper proxy made selection worse; CLW: an ungated promotion regressed a protected capability; SYNTH-2: inheritance is worth two evaluations.

Ranking: (1) blocks every gate-5 attempt outright; (3) produces false positives when (1) is fixed; (2) caps how far any fix can go.

## What the field already does about (3)
HGM selects agents by **clade metaproductivity** (descendants' results), which is exactly "is this a better improver?" rather than "did it score well?". RRSI regularises selection against overfitting. CAIN has not tested either.

## Next campaign — CROWN-1 (designed, NOT run)
- **Question:** does selecting improvers by descendant productivity (HGM-style) produce lineages that keep discovering validated improvements longer than selecting by own score?
- **Substrate:** an open-ended task stream whose difficulty grows each generation (no ceiling at ≤5 generations — verify in a pilot that the frozen baseline never exceeds 0.8 at generation 6).
- **Arms (matched evaluation budget, same frozen start, same task stream):** A own-score selection (current CAIN); B clade-metaproductivity selection; C random selection; D frozen improver.
- **Primary outcome:** validated improvements per 1,000 evaluations in generations 3–6 on held-out families, sealed evaluator outside improver control, regression gate on all earlier families.
- **Gate-5 test:** slope of B's rate over generations > slope of A's, on ≥2 fresh salts, CI excluding 0.
- **Kill criterion:** if C ≥ B within CI (as in PRS-1), report "selection rule adds nothing" and stop.
