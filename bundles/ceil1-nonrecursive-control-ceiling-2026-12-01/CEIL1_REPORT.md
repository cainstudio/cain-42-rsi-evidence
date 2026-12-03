# CEIL-1 — the non-recursive control ceiling

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED

**Verdict:** `CEILING_CONFIRMED`

Of 9 contrasts against non-recursive controls, 1 clear the 0.05 SESOI (K12I). Against the *strongest* controls (human library, restart, frozen parent, compute-matched blind refinement) 1/8 clear it (K12I); on sealed studies only, 0/4. 2 contrasts sit at the ceiling and 6 are underpowered. Every double-compute contrast that was run (1) is beaten, so the line does clear *more compute*; the ceiling is the better method, not the budget.

| id | study | sealed | control class | treatment | control | diff | MDE | class |
|---|---|---|---|---|---|---|---|---|
| K8L | KSR-8 live | yes | COMPUTE_MATCHED | 0.888889 | 0.888889 | +0.0000 | — | CEILING |
| K8S | KSR-8 symbolic | yes | RESTART | 0.3236 | 0.3354 | -0.0118 | 0.0178 | UNDERPOWERED |
| K8H | KSR-8 symbolic | yes | HUMAN_LIBRARY | 0.3236 | 0.3215 | +0.0021 | 0.0178 | UNDERPOWERED |
| K11R | KSR-11 | local | RESTART | 0.67806 | 0.69553 | -0.0175 | 0.0150 | CEILING |
| K11C | KSR-11 | local | RESTART | 0.705132 | 0.69553 | +0.0096 | 0.0150 | UNDERPOWERED |
| K11D | KSR-11 | local | DOUBLE_COMPUTE | 0.67806 | 0.676432 | +0.0016 | 0.0150 | UNDERPOWERED |
| K12I | KSR-12 | local | HUMAN_LIBRARY | — | — | +0.0587 | 0.0349 | BEATEN_AT_SESOI |
| K12B | KSR-12 | local | HUMAN_LIBRARY | — | — | +0.0300 | 0.0412 | UNDERPOWERED |
| LEX | LEX-1 | yes | FROZEN_PARENT | — | — | -0.0121 | 0.0654 | UNDERPOWERED |

## Hypotheses

- **H1_STRONG_CONTROL_CEILING** — at most half of the strong non-recursive contrasts clear the 0.05 SESOI → observed **1/8** → **SUPPORTED**
- **H2_COMPUTE_IS_NOT_A_METHOD** — a double-compute control is beaten more often than a human/restart control → observed **double 0/1 vs strong 1/8** → **NOT_SUPPORTED**
- **H3_MOSTLY_CEILING** — ceiling or underpowered covers at least half of all contrasts → observed **8/9** → **SUPPORTED**

## Limits

- Record-level: no study is re-executed; every mean is read from the cited artifact at a recorded JSON pointer.
- The contrasts span different endpoints and task families; counts are descriptive, not a meta-analytic estimate.
- SESOI 0.05 is this docket's common threshold; a study with a smaller own gate is still graded at 0.05.
- KSR-12 rows are difference-of-means from the report's contrasts, not a paired CI, at the design n.
- KSR-11 and KSR-12 are not yet sealed on a public surface (sealed=false) and are excluded from the sealed counts.
- KSR-8's symbolic values are the report's 4-decimal progression; the MDE is the LEVEL_1 paired MDE.
- No external reviewer; the same team wrote every cited study and this docket.
