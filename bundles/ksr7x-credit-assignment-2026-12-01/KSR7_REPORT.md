# KSR-7 — four-phase sealed record

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED

**Overall:** **NOT_SUPPORTED**. First-order discovery and cross-domain mechanism transfer are real. Three successive repairs (proxy, representation, generator) did not unlock a second admitted generation. The double bottleneck is measured: selection loses 0.075–0.081 to the pool oracle, and the pool oracle beats the best declared heuristic by only 0.0125.

## The four phases

| phase | question | sealed result | verdict |
|---|---|---|---|
| KSR-7 | does the improver improve the improver? | H1 +0.355 INT / +0.233 BOOL; H8 +0.363 / +0.262; 1 admission per lineage | NOT_SUPPORTED |
| KSR-7B | was the plateau a credit-assignment failure? | proxy rho 0.150→0.696 INT; admissions still 1; compute-matched diff +0.000 / +0.028 | NOT_SUPPORTED |
| KSR-7C | does representation expansion create candidates? | space ratio 1.03× INT / 1.01× BOOL; final diff +0.000 / +0.000 | NOT_SUPPORTED |
| KSR-7D | selection or expressive ceiling? | oracle−selected +0.081 INT / +0.075 BOOL; oracle−best human +0.013 | double bottleneck |

## Gates

| gate | name | verdict |
|---|---|---|
| A | Autonomous research-question discovery | **PARTIAL** |
| B | Novel improvement-mechanism synthesis | **NOT_SUPPORTED** |
| C | Meta-improvement | **NOT_SUPPORTED** |
| D | Multigenerational compounding | **NOT_SUPPORTED** |
| E | Cross-domain transfer | **PARTIAL** |
| F | Failure-memory learning | **NOT_SUPPORTED** |
| G | Statistical validity | **SUPPORTED** |
| H | Independent reproduction | **BLOCKED** |
| I | Governed execution | **SUPPORTED** |
| J | Cost efficiency | **NOT_SUPPORTED** |
| K | Validated improvement per unit compute/cost | **NOT_SUPPORTED** |

## What this establishes

- A discovered priority program beats the frozen default on unseen sealed tasks in both domains (INT 0.762 vs 0.407; BOOL 0.592 vs 0.358).
- A priority mechanism discovered in one domain works unchanged in the other (INT +0.363, BOOL +0.262).
- Governed admission: every accepted generation consumed exactly one single-use production permit; the proposer cannot self-authorise; replay is refused.
- The shipped evaluation proxy was measurably degenerate and is repairable: rank correlation with sealed performance rises from 0.15 to 0.70 on INT when the pilot's object budget is raised (KSR-7B).
- The bottleneck is localised: selection loses 0.075-0.081 sealed points against the pool oracle, while the pool oracle beats the best human heuristic by only 0.0125 (KSR-7D).

## What failed

- The improver does not improve the improver (H3), and no tested repair produced a second admitted generation (H4; KSR-7B/7C).
- No mechanism beyond the declared library (H11); the pool oracle's +0.0125 over the best human is below SESOI.
- Failure memory did not raise sealed capability (H6).
- Recursion is more expensive per admission than the conventional control (H7).
- Process transfer is negative on BOOL (H9).
- Expanding the behaviour signature did not expand the evaluated candidate set (KSR-7C: 1.01-1.03x at equal M).
- The live-model priority proposals beat the best human by +0.008 in both domains, below SESOI (B10, descriptive, $0.002).

## What remains unknown

- Whether a mechanism family with new primitives (not new selection or signatures) beats the declared library on unseen tasks.
- Whether a selection signal at rho >= 0.90 can convert the 0.075-0.081 oracle headroom into sealed capability.
- Whether any of this transfers outside constructed DSL tasks.
- Whether an external reviewer reproduces the record (0 attestations).

## Cost
CPU only; model probe 2 calls, $0.002037; campaign seconds 232.7 / 171.8 / 198.0.

## Next

(1) Expand the priority grammar with new primitive features and operators against a random-feature control; (2) size selection to rho>=0.90 on a held-out split (paired, MDE<=0.05); (3) admit only on a sealed-predictive split; (4) keep NR_LONG and NR_RESTART compute-matched; (5) preregister MDE and the four-outcome rule; (6) require the pool oracle to beat the best human by >=0.05 before a multi-generation run is worth its compute.


A new mechanism family plus a rho>=0.90 selector produces at least two admitted generations that beat the conventional control at equal evaluations.


The public status remains: **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**.
