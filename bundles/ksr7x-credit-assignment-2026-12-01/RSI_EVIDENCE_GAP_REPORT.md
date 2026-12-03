# KSR-7 evidence-gap report

Status: **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED** · generated 2026-12-01T19:41:07Z · 0 model calls, $0.

## What the 675 sealed records actually contain

| field | fraction of bundles recording it |
|---|---|
| compute_budget | 0.647 |
| confidence_interval | 0.194 |
| controls | 0.494 |
| effect_size_sesoi | 0.237 |
| limitations | 0.802 |
| mde_or_power | 0.152 |
| model_identifier | 0.881 |
| multiple_comparison_correction | 0.149 |
| p_value | 0.107 |
| preregistration | 0.921 |
| replication | 0.652 |
| seeds_or_salts | 0.816 |

The baseline reports every absent field as **NOT_RECORDED**; it never infers a value. The largest gaps are
`p_value`, `multiple_comparison_correction`, `mde_or_power`.

## Scientific vs engineering status

- Sealed bundles: **675**; ALLOWED seals **669**, DENIED **6**.
- Bundles that are ALLOWED but scientifically **negative, partial or inconclusive**: **198**.
  An ALLOWED seal means the bundle re-verified at sealing time. It is not a scientific success.
- External reproductions: **0**; independent reviews: **0**.

## What KSR-7 adds

- Pre-registered 12 hypotheses, 9 arms, 3 committed salts, 200 sealed tasks per domain, unit = one sealed task,
  Holm across 16 gated contrasts, SESOI 0.05, MDE reported for every contrast.
- **First-order discovery: SUPPORTED**
  (INT +0.355, BOOL +0.233), and **cross-domain mechanism transfer: SUPPORTED** (INT +0.363, BOOL +0.262).
- **The improver does not improve the improver**: H3/H4/H5/H6/H9/H11 fail; only one generation is admitted per
  lineage. This is a plateau, reported as a plateau.
- Governance: **65/65** admissions with a consumed permit; proposer self-admission
  refused in every job; every replay refused (already-consumed or expired, D3).
- External reproduction: **EXTERNAL_REPRODUCTION_PENDING**; the kit ships clean-copy reproduction and an
  offline verifier, not an outside attestation.

## The gap that matters

The bottleneck is **not recursion depth**. It is the **acceptance signal** (a 24-task dev/verify gate that
saturates and is optimistic against the sealed endpoint) and the **declared representation** (the priority
program cannot beat the best hand-written heuristic). Every future KSR cycle must state its MDE, size its
evaluation to that MDE and test a representation expansion against a compute-matched control.
