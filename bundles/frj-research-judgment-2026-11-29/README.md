# FRJ — research judgment: which experiments are worth running

Status: **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

Verdict: **RESEARCH_JUDGMENT_SUPPORTED** · G12 PASS · G4 NOT_TESTABLE

| arm | regret salt1 | regret salt2 | correct decisions s1/s2 | experiments s1/s2 | trap spend s1/s2 |
|---|---|---|---|---|---|
| NEVER | 3.51624 | 4.468037 | 0.675/0.645 | 0.0/0.0 | 0.0/0.0 |
| RANDOM | 8.967742 | 9.309902 | 0.7175/0.7125 | 6.12/6.135 | 2.181/2.162875 |
| CHEAPEST | 8.414435 | 8.616217 | 0.73/0.735 | 8.71/8.655 | 2.0355/2.045 |
| ENTROPY | 9.012835 | 9.722058 | 0.715/0.7075 | 6.0225/6.05 | 4.519/4.531375 |
| MAGNITUDE | 9.004685 | 9.561317 | 0.7175/0.7025 | 7.355/7.4025 | 4.900875/4.982375 |
| MAGNITUDE_STOP | 8.828563 | 9.441463 | 0.72/0.7025 | 7.19/7.245 | 4.900875/4.982375 |
| VOI_BUDGET | 7.494155 | 7.54792 | 0.84/0.84 | 6.1925/6.2475 | 1.2925/1.264625 |
| VOI_STOP | 2.346565 | 2.675587 | 0.775/0.77 | 0.93/1.0425 | 0.0/0.0 |
| ORACLE | 0.0 | 0.0 | 1.0/1.0 | 0.0/0.0 | 0.0/0.0 |

## Hypotheses
- H1_voi_stop_beats_every_competitor: **SUPPORTED** — paired 95% bootstrap CI of (competitor regret - VOI_STOP regret) excludes 0 for every non-oracle competitor, both salts
- H2_knows_when_not_to_experiment: **SUPPORTED** — VOI_STOP regret <= 75% of NEVER's and VOI_STOP spend <= 25% of VOI_BUDGET's, both salts
- H3_trap_avoidance: **SUPPORTED** — VOI_STOP spends 0 on trap factors; ENTROPY and MAGNITUDE spend >= 50% of their spend on traps, both salts
- H4_curiosity_is_not_judgment: **SUPPORTED** — curiosity (ENTROPY) has higher regret than not experimenting at all, both salts
- H5_adapts_to_price: **SUPPORTED** — VOI_STOP runs at least twice as many experiments at the cheapest price as at the most expensive, both salts
- H6_integrity_and_independent_evaluation: **SUPPORTED** — every memory verifies, refuses a replay, detects tamper, has one colony decision and one evaluator record per world that agree, and refuses authority from memory
- H7_external_review: **BLOCKED** — no external reviewer

## Limits
- Constructed decision microcosm: the candidate questions (factors) are designed, not self-generated, so G4 is NOT_TESTABLE.
- Payoffs are linear in independent binary factors; myopic value of information is exact for single questions, not for joint ones.
- Trap factors are designed to be decision-irrelevant; the study measures whether a policy can tell.
- Deterministic draws from the committed salts; one host; the evaluator is a separate identity in the same process, not an independent organisation.
- External reviewer NOT OBTAINED; not general RSI, not AGI.

## Verify
`python3 -I verify_frj_offline.py .` (stdlib + cryptography; imports no CAIN code; re-derives every world from SALTS.json).
