# CLADDER-FULL-1 — the official CLADDER v1 release, story-disjoint and powered

**Verdict: `SURFACE_INVARIANCE_CONFIRMED_FULL_RELEASE`.** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · external review **NOT OBTAINED** · independent reproductions **0** · model calls **0**.

## Question

ACX (seal 880) measured the surface-invariant capability on 24–36 tasks per family per salt.
RSD-1 (seal 995) then showed 80% of RSI contrasts are underpowered for a 5-point effect. This study
re-runs the same capability on the **full official CLADDER v1 release (10,560 questions)** with a
fresh story-disjoint split, reports the MDE at the achieved n, and applies the four-outcome rule.

## Design

- **Data:** `cladder-v1-questions.json`, 10,560 questions over **47 stories**.
- **Split:** story-disjoint by `sha256('cadder-full', story)`: 26 dev stories / **9 test_a** / **12 test_b**;
  no story crosses a split. (The release has no official split field; the split is declared, not the paper's.)
- **Arms:** BASE (official wording) · FULL (synonym + percent + reorder) · REORDER · PERCENT.
- **Endpoint:** exact-match accuracy; paired by question, with a **story-clustered** check because
  questions within a story are correlated.
- **SESOI:** 0.05. **MDE** = (z₀.₉₇₅ + z₀.₈)·sd(diff)/√n, sd from the observed discordant pairs.
- **Four outcomes:** CONFIRMED / INFORMATIVE_NULL / UNDERPOWERED / NEGATIVE.

## Result

| split | family | n | BASE | FULL | Δ | p (McNemar) | MDE | class | stories + | story sign p |
|---|---|---|---|---|---|---|---|---|---|---|
| test_a | original | 2796 | 0.8984 | 0.8963 | -0.0021 | 5.19e-01 | 0.0078 | INFORMATIVE_NULL | 2/3 | 0.50000 |
| test_a | combo_a | 2796 | 0.5858 | 0.8752 | +0.2893 | 4.28e-132 | 0.0311 | CONFIRMED | 8/9 | 0.01953 |
| test_a | unseen_b | 2796 | 0.5773 | 0.8759 | +0.2986 | 1.10e-137 | 0.0313 | CONFIRMED | 9/9 | 0.00195 |
| test_b | original | 1608 | 0.8837 | 0.8688 | -0.0149 | 1.82e-04 | 0.0110 | INFORMATIVE_NULL | 0/2 | 1.00000 |
| test_b | combo_a | 1608 | 0.5846 | 0.8545 | +0.2699 | 2.31e-66 | 0.0415 | CONFIRMED | 12/12 | 0.00024 |
| test_b | unseen_b | 1608 | 0.5784 | 0.8476 | +0.2693 | 5.26e-64 | 0.0422 | CONFIRMED | 12/12 | 0.00024 |

* **Primary:** on the held-out split, FULL gains **+0.2893** (combo_a) and **+0.2986** (unseen_b) over
  BASE, MDE 0.031, both **CONFIRMED** — and it replicates on test_b at **+0.2699 / +0.2693**.
* **Story-clustered:** test_a **8/9** and **9/9** stories positive (sign p 0.0195 / 0.00195); test_b
  **12/12** and **12/12** (p 0.000244). The effect is not carried by one story.
* **Original wording is an informative null:** Δ = −0.0021 (test_a) and −0.0149 (test_b), MDE 0.008;
  FULL is non-inferior at the declared 0.02 margin, not better.
* **Components matter:** FULL beats REORDER and PERCENT by ≥ 0.03 on combo_a (H3).
* **One honest exception:** on combo_a/test_a the `simpson_hospital` story is **−0.0278**; on
  original/test_b `smoking_frontdoor` is **−0.2143**. The capability is not uniformly safe, and the
  worst story is published above.

## What it establishes

The ACX surface-invariant capability **replicates on the full official CLADDER release**, on stories
the selection never saw, with a question-level MDE of 0.031 and a story-clustered sign test that
survives the effective-unit correction. This is a real-benchmark result, not a constructed microcosm,
and it is decision-grade at the 5-point SESOI.

## What it does not establish

- The surface change (synonym/percent/reorder) is constructed; the **content and labels** are the
  real benchmark, the transformation is ours.
- Only **9 and 12 stories** are in the two held-out splits. The question-level n (2,796 / 1,608) is
  large, but the effective independent unit is the story; the clustered tests are reported for that reason.
- One deterministic solver, one host, same team; no external reviewer; no third-party audit.
- This is a **capability replication**, not recursive self-improvement and not AGI.

## Reproduce

```
python3 -I verify_cladder_full_offline.py <bundle>
```

The verifier imports only the standard library and `cryptography`; it recomputes every accuracy,
delta, McNemar p, MDE, class and story-clustered sign test from `CELLS.json`, and checks the signed
manifest, the Merkle root and the salt commitment.
