# E231 limitations

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

- Constructed domains: the source is constructed string families; the target is the constructed E186 integer-tuple hierarchy.
- **Method-only transfer.** The procedure moved; the learned content did not. No macro learned on strings was evaluated on integers.
- **Depth is not matched.** Candidate budget (24,000) and library-entry depth (4) are matched, but a learned macro composes up to 6 primitives, so the method can reach a 24-primitive composition while the scratch arm reaches 4. The 48,000-candidate control rules out a simple budget effect, not a depth effect.
- **Small H1 effect.** The context-vs-random-macro contrast is 5 discordant pairs, all in the method's favour; the exact test is valid but the effect is small and one salt set.
- **Superset structure.** The method library contains the primitives, so every scratch solve also appears in the method arm (0 losses). The +22 is additional reach from composed macros, not an independent head-to-head sample.
- **Random memory also helps.** The raw arm (54) also beats scratch (37); most of the gain is from having some macro library. Only 5 tasks separate selective from random memory.
- Same team wrote the source method, target domain, engine and verifier; no external reviewer.
- Public verification is record-level; the engine source is withheld. Same-code reproduction in a separate process is not an independent reproduction.
- The preregistered engine sketch was corrected after the freeze; DEVIATION-1 is recorded with both engine hashes.
- No model was called; no weights were trained; the evidence key is self-generated (integrity, not identity).
