# E236 — Recursive self-improvement (Track D/E, session c8)

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

6 families × 3 fresh salts = 864 sealed tasks, 8 library generations, DGM-style archive parent selection vs greedy.

| hypothesis | verdict | wins vs losses |
|---|---|---|
| H-D1 | NOT_SUPPORTED | 27 vs 16 |
| H-D2 | SUPPORTED | 203 vs 6 |
| H-E1 | NOT_SUPPORTED | 0 vs 0 |
| H-E2 | SUPPORTED | 22 vs 3 |
| H-D3 | SUPPORTED | 208 vs 10 |

- **Archive vs greedy: not significant.** H-D1 was preregistered with a null prediction, and the null is what was observed.
- **Saturation, reported with its cause:** greedy G8 = G4 on all 18 family-salts. The 16-task development set saturates, so later generations have nothing new to learn from. The archive reaches the same plateau later (H-E2 is catch-up, not continued improvement).
- Both lineages beat the depth-4 primitive search (H-D2) and a random library (H-D3).
- **This is library-generation improvement in a designed domain, not improvement of the improvement process.** No compounding was demonstrated. RSI stays EXPERIMENTAL.
- The E238 lever (c8): a growing curriculum or persistent continuation, so the development signal does not saturate.
