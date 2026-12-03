# CSP-1 — cost-sensitive primitive selection

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL.

Preregistered fixed 4,600-row budget per salt pair, 48 held-out H3 worlds per pair, two fresh salts.

**Verdict:** `NOT_SUPPORTED`.

## Result

| arm | solved (of 96) |
|---|---|
| FLAT | 84 |
| HUMAN | 84 |
| RANDOM | 84 |
| COST | 75 |
| FROZEN | 67 |

## Why the cost-aware rule failed

COST scored 75; FLAT, HUMAN and RANDOM all scored 84; FROZEN scored 67. On salt 2 the cost rule picked (32,16,96) because it solved 65 of the 75 meta worlds under budget, one more than (32,32,128) at 64; on the held-out target it solved fewer. The meta-budget objective did not transfer. The RDX-2 solve-rate rule and a uniform random pick tie, so neither selection rule adds value over chance.

**H5 is a design error, not evidence:** the pre-registered budget rule permits overshoot up to one procedure's cost (spend+16 <= budget, then deduct the actual cost), while H5 required spend <= 4,600 and identical spend across arms. Both clauses are wrong. The primary H1/H2 conclusions do not depend on H5.

## Hypotheses

- **H1_cost_beats_random** — NOT SUPPORTED: COST - RANDOM >= +4 solved worlds (pooled, 95% CI lower > 0) → {'ci95': [-0.1524, -0.0351], 'mde': 0.0838, 'mean': -0.0938, 'n': 96, 'nonties': 9, 'p': 1.0, 'wins': 0}
- **H2_cost_beats_flat** — NOT SUPPORTED: COST - FLAT >= +2 solved worlds → {'ci95': [-0.1524, -0.0351], 'mde': 0.0838, 'mean': -0.0938, 'n': 96, 'nonties': 9, 'p': 1.0, 'wins': 0}
- **H3_cost_beats_frozen** — NOT SUPPORTED: COST - FROZEN >= +2 solved worlds → {'ci95': [0.0206, 0.146], 'mde': 0.0896, 'mean': 0.0833, 'n': 96, 'nonties': 10, 'p': 0.010742, 'wins': 9}
- **H4_both_salts** — NOT SUPPORTED: COST beats RANDOM on each salt → [{'H1': 0.0, 'H2': 0.0}, {'H1': -0.1875, 'H2': -0.1875}]
- **H5_equal_budget** — NOT SUPPORTED: every arm spends <= 4,600 rows per salt pair and the budget is identical → {'COST': [4608, 3760], 'FLAT': [4608, 4480], 'FROZEN': [4224, 3936], 'HUMAN': [4688, 4592], 'RANDOM': [4688, 4592]}
- **H6_far_no_harm** — SUPPORTED: on H5, COST >= FROZEN - 2 → {'ci95': [0.0168, 0.1915], 'mde': 0.1249, 'mean': 0.1042, 'n': 48, 'nonties': 5, 'p': 0.03125, 'wins': 5}

## What this rules out

Maximising meta-dev solves per budget is not a transferable selection rule on this class. Combined with RDX-2 (random ties the solve-rate rule), the bottleneck is that the procedure grid has no stable signal: many procedures tie, and the winner on meta-dev is not the winner on the held-out salt.

**Limit:** constructed pair-XOR microcosm; 12-point grid; one host; no external reviewer.
