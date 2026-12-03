# KSR-7 — Supreme open-ended recursive intelligence ascent

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED

**Overall:** **NOT_SUPPORTED**. First-order discovery and cross-domain *mechanism* transfer are real.
The improver does **not** improve the improver: after one admitted generation every lineage plateaus.

## Gates

| gate | name | verdict | basis |
|---|---|---|---|
| A | Autonomous research-question discovery | **PARTIAL** | H1 first-order discovery is real and replicated (+0.355 INT, +0.233 BOOL vs frozen G0). But the research questions were operator-written; CAIN selected strategies, not questions. |
| B | Novel improvement-mechanism discovery | **NOT_SUPPORTED** | The discovered priority program beats G0 but does not beat the best declared heuristic (INT -0.038, BOOL +0.002 < SESOI). No mechanism outside the declared library. |
| C | Demonstrated meta-improvement | **NOT_SUPPORTED** | H3: INT identical by construction, BOOL -0.011. The improver did not improve the improver. |
| D | Recursive plateau reduction | **NOT_SUPPORTED** | The plateau was located (acceptance resolution + priority leverage + representation) but not reduced: no second generation was admitted on any salt to test a reduction. |
| E | Multigenerational improvement | **NOT_SUPPORTED** | H4 fails: exactly one admission per lineage in 6/6; no further admitted generation on any salt. |
| F | Cross-domain transfer | **PARTIAL** | H8 mechanism transfer supported in both directions (+0.363 INT, +0.262 BOOL). H9 process transfer fails (INT structural, BOOL -0.067 CONFIRMED negative). |
| G | Failure-memory learning | **NOT_SUPPORTED** | H6: INT identical, BOOL +0.005 (informative null, MDE 0.008); memory lowered evaluations without raising sealed capability. |
| H | Statistical validity | **SUPPORTED** | Preregistered, 3 salts, n=600/domain, paired unit, Holm, CIs, SESOI, MDE; structural identities reported as such. |
| I | Independent reproduction | **BLOCKED** | EXTERNAL_REPRODUCTION_PENDING: clean-copy kit and offline verifier ship, 0 outside attestations. |
| J | Governed execution | **SUPPORTED** | 65/65 admissions consumed exactly one production JIT permit; proposer self-admission refused 12/12; replay refused 12/12 (10 already-consumed, 2 expired; D3 correction of the frozen predicate). |
| K | Cost efficiency | **NOT_SUPPORTED** | H7 fails: 381.7 vs 295.0 meta evaluations per admission (INT), 392.5 vs 221.3 (BOOL). |

## The campaign

Three committed salts, two domains (integer arithmetic, boolean), nine arms, five generations, 150 meta
evaluations per generation, 200 sealed tasks per salt per domain (n=600 paired per domain). 0 model calls, $0.

## What worked

- **H1 (both domains):** INT **0.762 vs 0.407**
  (d=+0.355, CI [0.3149602865344975, 0.3950397134655025]); BOOL **0.592 vs
  0.358** (d=+0.233). Holm p < 0.001.
- **H8 mechanism transfer:** INT **+0.363**, BOOL **+0.262**,
  both CONFIRMED with Holm.

## What failed, and why

- **The plateau is structural.** Each lineage admitted exactly **one** generation. On INT the recursive and
  restart arms chose the *same candidate* in **5/5 generations** on all three salts, so H2/H3/H6/H9 are
  identities, not tests. On BOOL the second-order contrast is **-0.011**.
- **The acceptance signal saturates.** The generation-1 incumbent scored 0.875 on 24 dev tasks but 0.762 on
  the sealed set; no later candidate cleared the 24-task dev+verify gate. The gate's MDE is 0.06-0.20, larger
  than the 0.05 effect it is meant to detect.
- **No new mechanism.** The best declared heuristic reaches 0.800 on INT against the discovered 0.762
  (H11: -0.038); on BOOL it is a null at MDE 0.005.
- **Cost.** 382 vs 295 meta
  evaluations per admission on INT; 392 vs
  221 on BOOL.

## Governance

65 admissions, 65 consumed permits; proposer
self-admission refused in 12/12 jobs; every replay refused.
The frozen predicate counted 2 TTL-expired refusals as failures; D3 corrects the predicate on unchanged rows
and the correction is published beside the as-shipped result.

## Next

**KSR-8: resolution-matched acceptance and representation expansion.** Size the evaluation to the effect,
admit only on a sealed-predictive split, expand the priority grammar against a random-feature control, and
keep the compute-matched controls. The plateau is an evaluation and representation problem, not a recursion
problem.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED.** External reproduction:
**EXTERNAL_REPRODUCTION_PENDING** (0 outside attestations).
