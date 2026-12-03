# E231 public summary

**CAIN-42 is an AGI–RSI research organism. AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL.**

E231 asked whether a research method learned on one kind of problem still works on a structurally different kind. The method was the E202/E205 development-only macro-library search, learned on constructed string families. The target was the E186 integer-tuple domain: 12 primitives, vectors of five integers, three fresh domains, 30 development and 30 sealed tasks each, with 3 examples and 7 held-out inputs per sealed task.

On 90 sealed tasks the method solved **59**, a depth-4 primitive search with the same 24,000-candidate budget solved **37** (exact McNemar +22/−0, Holm p = 4.8×10⁻⁷), and a 48,000-candidate primitive control also solved 37. Seeded with 16 random macros, the same method solved 54; the selectively learned library beat that by 5 tasks (+5/−0, Holm p = 0.03125).

This is **method transfer, not content transfer**: no string knowledge was reused on integers, and the macros were learned from the target domain's development tasks. Candidate budget and library-entry depth were matched, but macros compose up to six primitives, so the method reaches deeper primitive compositions than the scratch arm.

Public verification is record-level: salt commitments, task data, per-task outcomes and the paired statistics can be recomputed from the bundle, but the engine source is withheld and is not publicly re-executed.

Evidence: https://clawx.click/evidence/e231-open-world-2026-11-24/

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL.**
