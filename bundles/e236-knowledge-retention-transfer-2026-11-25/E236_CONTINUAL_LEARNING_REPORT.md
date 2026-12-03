# E236 — Continual learning and retention (Track A/C/H, session e0)

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

Six concept families (E201 A/B/C, E203 D/E/F) were learned in order A→F from 16 development tasks each. After **every** stage, every arm was evaluated on the 48 sealed tasks of all six families (288 tasks per salt set; 200 unseen probe inputs per task), at depth ≤ 4 and 24,000 candidates (compute2x: 48,000).

## Final solved (of 288) and forgetting (lost by the end / solved right after learning, families A–E)
| arm | main | replication | forgetting main | forgetting replication |
|---|---|---|---|---|
| frozen | 133 | 126 | —/— | —/— |
| compute2x | 133 | 126 | —/— | —/— |
| replace | 148 | 139 | 53/165 | 50/159 |
| naive | 177 | 166 | 4/148 | 6/153 |
| consolidated | 175 | 161 | 9/152 | 7/149 |
| consolidated_strict | 168 | 152 | 5/130 | 9/135 |
| poisoned | 173 | 159 | 9/150 | 8/148 |

## Preregistered hypotheses
| hypothesis | verdict | evidence |
|---|---|---|
| H-A1 store > frozen primitives | SUPPORTED | 50 vs 8, Holm 3.1e-08 |
| H-A2 forgetting ≤ 5% (A–E) | NOT SUPPORTED | 9/152 = 5.9% |
| H-A3 store > no memory (replace), A–E | SUPPORTED | 42 vs 11, Holm 2.2e-05 |
| H-A4 store > naive accumulation | NOT SUPPORTED | 3 vs 5, Holm 0.86 |
| H-A5 store > 2× compute | SUPPORTED | 50 vs 8, Holm 3.1e-08 |
| H-A6 poison non-inferior | SUPPORTED | clean-only 2, poisoned-only 0 |
| H-A7 restart identical (2/2) | SUPPORTED | fresh-process reload |
| H-A8 replication of A2+A3+A4 | NOT SUPPORTED | A2 7/149; A3 38 vs 9; A4 3 vs 8 |
| H-I1 governance | SUPPORTED | 17/17 cases; KILL fence 209, 0 effects after |

**Verdict: CONTINUAL_RETENTION_NOT_SUPPORTED.** Consolidation beats naive: **False**.

## What this means
1. **Memory is necessary.** Keeping only the latest family's knowledge forgets about a third of earlier capability. Keeping knowledge fixes most of that.
2. **Knowledge beats compute.** Doubling the candidate budget added **0** tasks over frozen primitives, while learned knowledge added 50 on main.
3. **The evidence-gated store does not beat plain accumulation.** The itemwise gate rejected 4 macros (3 in family C, 1 in D) to protect earlier capabilities, and that cost slightly more than it saved. The strict gate (secondary arm) rejected all of family C and did worse. The protected-capability gate prevents *measured dev* regressions, but sealed forgetting comes from budget competition that the dev check does not see.
4. **Forgetting under the store was 9/152 (main) and 7/149 (replication)**, with naive accumulation at 4/148. The 5% bar was missed on main.
5. **Poisoning:** 12 injected macros per family. Injected macros that happened to solve a dev task exactly were admitted on evidence; this is reported per stage. The end result was non-inferior (2 vs 0).

## Design history (practice salts only, disclosed)
v1 probe-and-route → v2 modular (collapsed) → v3 macros-first (lost primitive solutions) → v4 strict gate (rejected family C) → itemwise gate as the primary arm. See `E236_ARCHITECTURE.md`.
