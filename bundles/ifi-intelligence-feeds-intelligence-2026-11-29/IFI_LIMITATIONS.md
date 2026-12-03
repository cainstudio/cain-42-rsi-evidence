# IFI-1 — limitations

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · external review: NOT OBTAINED · independent reproductions: 0**

1. **Constructed domain with planted structure.** Targets are compositions of 6 hidden motifs over 8
   permutations of Z/64. The inheritance result (H2) is partly by construction: generation-2+ targets are
   deeper than an un-augmented library can reach at the 1500-evaluation budget.
2. **The research-process grammar is operator-authored.** The organism generates macros by counting its own
   verified solutions (no macro is hand-listed), but the improver knobs (Lmax, m, fmin, prior, depth, cap) and
   the meta-improver's neighbourhood are declared by us. This tests generated candidates, not invented mechanisms.
3. **The level-3 result (H5) is confounded with meta-compute.** The improved meta-improver M* (radius 2) scored
   78 candidate improvers over 2 steps; M0 (radius 1) scored 28 over 3 steps. "Improving the meta-improver"
   here means "search the process space more widely" — it bought a better improver with ~2.8x more meta-dev
   campaigns. M* was chosen on a salt no meta-step read, and it beat M0's 2-step improver on both sealed salts,
   but a compute-matched meta comparison was not run.
4. **Repeated improvement did not hold on sealed tasks (H3, H4 fail).** M0 adopted three consecutive process
   changes on meta-dev, but on sealed salt 2 the third-generation improver scored lower than the second (52 vs 56).
   Meta-dev gains are an unreliable selection signal at this sample size — the same finding as E423-R/E443-M.
5. **Generations 3-4 are near zero for every arm and transfer is 0/24 everywhere (H6 fails).** The search budget,
   not the process, is the ceiling at depth; the interleaved transfer family was never solved.
6. Two sealed salts, 24 sealed tasks per generation, one host, in-process (no MCPGate hop), 0 model calls.
   The public verifier is record-level; the private full re-execution of every sealed arm passed 65/65.
