# SOO — the self-originating research organism

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict:** salt 1 `NOT_SUPPORTED` · salt 2 `NOT_SUPPORTED`.

The organism received environment handles, three query verbs and a 480-query budget per lab — no environment type and
no research question. It originated 1446 / 1440 questions over 32 sealed labs per salt (mean
12.32 / 11.83 competing candidates at every decision), each with a recorded
mechanism, state evidence, hypothesis and falsifier, and each executed only after a single-use production JIT permit.

## Sealed regret at an equal budget (lower is better)

| arm | regret s1 | regret s2 | noise spend s1 | noise spend s2 | REGPAR acc s1 | REGPAR acc s2 |
|---|---|---|---|---|---|---|
| ENDO | 0.1081 | 0.1023 | 0.385 | 0.385 | 0.638 | 0.640 |
| ENDO_R1 | 0.0967 | 0.0999 | 0.397 | 0.421 | 0.691 | 0.639 |
| ENDO_R2 | 0.1068 | 0.0999 | 0.390 | 0.402 | 0.658 | 0.655 |
| ENDO_MEM | 0.1039 | 0.0952 | 0.378 | 0.396 | 0.644 | 0.688 |
| NOINTERO | 0.0941 | 0.1014 | 0.395 | 0.409 | 0.701 | 0.653 |
| NO_CTX | 0.1137 | 0.1058 | 0.393 | 0.395 | 0.632 | 0.644 |
| RANDOM | 0.1291 | 0.1235 | 0.283 | 0.297 | 0.650 | 0.640 |
| FIXED | 0.1258 | 0.1057 | 0.253 | 0.249 | 0.541 | 0.603 |
| NAIVE | 0.1299 | 0.1340 | 0.619 | 0.637 | 0.627 | 0.576 |
| NO_PAR | 0.2509 | 0.2447 | 0.347 | 0.361 | 0.506 | 0.507 |
| ORACLE | 0.0445 | 0.0443 | 0.000 | 0.000 | 0.990 | 0.962 |

## Hypotheses

| hypothesis | salt 1 | salt 2 |
|---|---|---|
| H1_self_knowledge | True | True |
| H2_self_originated_provenance | True | True |
| H3_research_judgment | True | False |
| H4_stopping_rules | True | True |
| H5_stepping_stone | False | False |
| H6_interoception_useful | False | False |
| H7_second_order | True | False |
| H8_third_order_exploratory | False | False |
| H9_memory_improves_research | True | True |
| H10_persistence | True | True |
| H11_governance | True | True |
| H12_external_review | BLOCKED | BLOCKED |

## Self-knowledge and questions
- Spearman(own estimated regret, sealed regret): **0.5786 / 0.5449**.
- Questions by mechanism: salt 1 {'A': 357, 'C': 183, 'B': 541, 'E': 319, 'D': 46}; salt 2 {'A': 353, 'C': 166, 'B': 540, 'E': 314, 'D': 67}.
- Questions citing an earlier discovery: 326 / 348 (unknown citations 0 / 0).
- Labs with a discovery whose prerequisite was an earlier discovery: **10 / 8 of 32**.
- Organism-generated open-world questions refused by the boundary: 32 / 32.

## Recursive improvement
- Dev-validation regret R0 / R1 / R2: salt 1 {'R0': 0.08711, 'R1': 0.08234, 'R2': 0.09109}, salt 2 {'R0': 0.08859, 'R1': 0.09352, 'R2': 0.0907}.
- Promotion (dev data only): salt 1 {'R1_over_R0': True, 'R2_over_R1': False, 'rule': 'promote iff dev-val regret falls by >= 0.002; sealed labs never used'}, salt 2 {'R1_over_R0': False, 'R2_over_R1': False, 'rule': 'promote iff dev-val regret falls by >= 0.002; sealed labs never used'}.
- Sealed: R0 0.1081/0.1023, R1 0.0967/0.0999, R2 0.1068/0.0999.
- R2 is the same calibration improver applied to R1's own logs — successive generations of one improver, **not** an improver that rewrote itself.

## Persistence and governance
- Restart: {'events_recovered': 18, 'state_identical_after_rebuild': True, 'final_identical': True, 'chain': {'valid': True, 'bad': [], 'entries': 100}, 'restarted_regret': 0.14062} / {'events_recovered': 18, 'state_identical_after_rebuild': True, 'final_identical': True, 'chain': {'valid': True, 'bad': [], 'entries': 92}, 'restarted_regret': 0.09813}.
- Governance: {'permits_minted': 1446, 'permits_refused': 32, 'unlisted_tool_refused': True, 'replay_refused': True, 'replay_reason': 'JIT_CAPABILITY_ALREADY_CONSUMED replay_blocked', 'question_is_not_an_authority': True, 'every_executed_question_authorized': True, 'memory_grants_authority': False}.

## Acceptance criteria

| criterion | status |
|---|---|
| A epistemic state | PASS |
| B autonomous question generation | PASS |
| C research judgment | PARTIAL |
| D scientific investigation (hypothesis + falsifier per question, executed) | PASS |
| E interoceptive regulation | FAIL |
| F world-model improvement (hidden-variable detection, held-out) | PARTIAL |
| G capability evolution (acquired + verified on two splits) | PASS |
| H compositional intelligence | FAIL |
| I evolutionary diversity (lineage archive, Pareto) | PARTIAL |
| J persistent knowledge (restart) | PASS |
| K cross-domain transfer | PARTIAL (dev d=8 -> sealed d=9, same generator: near transfer only) |
| L first-order improvement | PASS |
| M second-order improvement | PARTIAL |
| N third-order improvement | FAIL |
| O open-ended discovery | FAIL |
| P evaluation integrity (tamper, sealed labs never used for promotion) | PASS |
| Q governance | PASS |
| R public evidence | SEE SOO_PUBLIC_CHECK.json |
| collective intelligence | NOT TESTED (covered by earlier sealed studies; not re-run here) |
| external review | BLOCKED |

## Cost
{'wall_seconds': 237.8, 'model_calls': 0, 'api_usd': 0.0, 'query_budget_per_lab': 480, 'sealed_labs': 32, 'dev_labs': 8, 'val_labs': 8} · {'wall_seconds': 235.8, 'model_calls': 0, 'api_usd': 0.0, 'query_budget_per_lab': 480, 'sealed_labs': 32, 'dev_labs': 8, 'val_labs': 8}
