# RCA-1 — root-cause analysis of the RSI plateau

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED

**Verdict:** `PLATEAU_DIAGNOSED` · 9 ranked causes · 0 model calls · external review NOT OBTAINED.

## The finding

The plateau is not a search-power problem. It is a decision-power, discovery-economics and independence problem: the only Level-E positive is a supplied evaluation rule, it cannot be discovered at any meta-budget tested, and the remaining conditioning route costs more than it can return.

## Ranked causes

| # | cause | type | evidence |
|---|---|---|---|
| 1 | The decision layer is underpowered across the line | statistical | `rsd-rsi-decidability-2026-11-30` (OMEGA-000000995) |
| 2 | The one powered Level-E test is below materiality | statistical | `levx-powered-level-e-2026-12-01` (OMEGA-000001538) |
| 3 | The Level-E positive is a supplied evaluation rule, not a discovered one | architectural | `ler1-level-e-replication-2026-12-01` (OMEGA-000001534) |
| 4 | Discovery of the rule is not identifiable and not economic | information-cost | `ler2-cost-of-discovery-2026-12-01` (OMEGA-000001539) |
| 5 | The remaining conditioning route is priced out | information-cost | `ler3-level-e-docket-2026-12-01` (OMEGA-000001548) |
| 6 | No compounding across generations | architectural | `ler1-level-e-replication-2026-12-01` (OMEGA-000001534) |
| 7 | Operator-declared spaces cap discovery | architectural | `rde-1-recursive-discovery-2026-12-01` (OMEGA-000001529) |
| 8 | Negative transfer and retention loss after domain change | domain | `levx-powered-level-e-2026-12-01` (OMEGA-000001538) |
| 9 | Zero independence | credibility | `level-e-reviewer-packet-2026-12-01` (OMEGA-000001563) |

## What each cause says

### 1. The decision layer is underpowered across the line

- **Subsystem:** statistical evaluator (statistical)
- **Competing explanation:** the effects themselves are absent, not the power
- **Repair hypothesis:** declare SESOI, paired unit, MDE and n before every run; refuse a verdict when MDE > SESOI
- **Disproof:** a study with MDE <= SESOI that still returns INFORMATIVE_NULL on the target effect
- **Evidence:** rsd-rsi-decidability-2026-11-30 · OMEGA-000000995
- **Numbers:** `{"median_mde": 0.16437746376367313, "underpowered_fraction": null}`

### 2. The one powered Level-E test is below materiality

- **Subsystem:** recursive improver (statistical)
- **Competing explanation:** the SESOI is set too high
- **Repair hypothesis:** raise the mechanism effect, not the budget: a changed research procedure must clear 0.10
- **Disproof:** a preregistered 0.10 effect on held-out families with a compute-matched control
- **Evidence:** levx-powered-level-e-2026-12-01 · OMEGA-000001538
- **Numbers:** `{"n_units": 175, "sesoi": 0.1}`

### 3. The Level-E positive is a supplied evaluation rule, not a discovered one

- **Subsystem:** promotion / evaluation rule (architectural)
- **Competing explanation:** the discovery procedure was under-tuned
- **Repair hypothesis:** treat the evaluation rule as a first-class object; require discovery, not supply
- **Disproof:** a discovery arm that matches the supplied gate at equal total budget
- **Evidence:** ler1-level-e-replication-2026-12-01 · OMEGA-000001534
- **Numbers:** `{"discovered_s1": 5.25, "discovered_s2": 3.8333333333333335, "frozen_s1": 0.16666666666666666, "frozen_s2": 0.0, "oracle_s1": 7.25, "oracle_s2": 7.083333333333333, "supplied_s1": 7.666666666666667, "supplied_s2": 6.833333333333333}`

### 4. Discovery of the rule is not identifiable and not economic

- **Subsystem:** meta-experiment design (information-cost)
- **Competing explanation:** the proxy is too noisy; a better diagnostic would fix it
- **Repair hypothesis:** a cheaper diagnostic or a rule whose value is regime-dependent
- **Disproof:** a meta-budget that reaches 0.90 selection accuracy and matches the supplied efficiency
- **Evidence:** ler2-cost-of-discovery-2026-12-01 · OMEGA-000001539
- **Numbers:** `{"best_screen_eff": 2.07, "best_selection_accuracy": 0.875, "supplied_eff": 2.73}`

### 5. The remaining conditioning route is priced out

- **Subsystem:** regime-conditioned evaluation (information-cost)
- **Competing explanation:** a control variate diagnostic could be cheaper
- **Repair hypothesis:** measure a CV-based regime diagnostic; if it costs < 0.078 true components, run it
- **Disproof:** a diagnostic whose cost is below the conditional headroom
- **Evidence:** ler3-level-e-docket-2026-12-01 · OMEGA-000001548
- **Numbers:** `{"headroom": 0.0781, "pilot_cost": 3.9861, "pilot_evals": 26240}`

### 6. No compounding across generations

- **Subsystem:** successor generation (architectural)
- **Competing explanation:** six generations is too short
- **Repair hypothesis:** a mechanism whose yield rises with accumulated evidence (not a fixed gate)
- **Disproof:** a monotone per-generation yield curve on both salts
- **Evidence:** ler1-level-e-replication-2026-12-01 · OMEGA-000001534
- **Numbers:** `{"gen6_minus_gen1": 0.083, "per_gen_supplied": [1.25, 1.5, 1.2916666666666667, 0.875, 1.0, 1.3333333333333333]}`

### 7. Operator-declared spaces cap discovery

- **Subsystem:** mechanism gamma / search space (architectural)
- **Competing explanation:** the search is weak, not the space
- **Repair hypothesis:** generate the space, not only search it; verify functional novelty
- **Disproof:** a generated mechanism outside the declared library that beats a matched random draw
- **Evidence:** rde-1-recursive-discovery-2026-12-01 · OMEGA-000001529
- **Numbers:** `{"note": "random draw from the same extended space matches or beats the search"}`

### 8. Negative transfer and retention loss after domain change

- **Subsystem:** knowledge inheritance / transfer (domain)
- **Competing explanation:** the shifted family is simply harder
- **Repair hypothesis:** condition inheritance on a revalidation in the receiving lineage
- **Disproof:** retention >= 0 on a shifted family with revalidated inheritance
- **Evidence:** levx-powered-level-e-2026-12-01 · OMEGA-000001538
- **Numbers:** `{"retention_H5": -0.3295}`

### 9. Zero independence

- **Subsystem:** evidence / external review (credibility)
- **Competing explanation:** the work is too new
- **Repair hypothesis:** the packet exists; the blocker is a person, not code
- **Disproof:** one signed external attestation
- **Evidence:** level-e-reviewer-packet-2026-12-01 · OMEGA-000001563
- **Numbers:** `{"attestations": 0}`

## Blockers

- REAL SURFACE: no non-saturated real surface with a credible baseline is available in the current authorized resources. The ARC-AGI-1 representation study was started and abandoned because the baseline solver solved 2/60 development tasks; publishing it would be a fabricated result.
- INDEPENDENCE: 0 external attestations. Every result is same-team, record-level reproduction. Level G is not reachable without an outside reviewer.
- MECHANISM: the only untested Level-E route (regime-conditioned gate selection) has headroom 0.078 against a diagnostic cost ≥3.99 at the required resolution. It is not a microcosm problem; it is an information-cost problem.

## Next

A real, non-saturated task with an existing credible solver — a code-repair benchmark with a working baseline, or one external reviewer running the existing packet — and a preregistered test of whether the supplied evaluation repair transfers to it. Budget: one benchmark run plus one reviewer, no model calls.

This is a diagnosis of sealed records, not a new experiment. It changes no verdict.
