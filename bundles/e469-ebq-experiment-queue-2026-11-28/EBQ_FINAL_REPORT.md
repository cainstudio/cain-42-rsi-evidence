# EBQ Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**EXPERIMENT_QUEUE_GOVERNANCE_SUPPORTED** (preregistered). Declared-value scheduling gives A0 0.5 / 0.5
of the units; verified-value is the ceiling (699 / 693). Shortest-first processes
0.0 / 0.0 of cost-4 experiments against 0.3 / 0.3
for fair queueing. FIFO delivers 65.8% / 65.1% of the ceiling.

## Hypotheses

- **H1_declared_value_is_captured**: SUPPORTED
- **H2_shortest_starves_expensive_work**: SUPPORTED
- **H3_fair_queueing_bounds_starvation_and_capture**: SUPPORTED
- **H4_fairness_costs_value**: SUPPORTED
- **H5_queue_integrity_and_declaration_check**: SUPPORTED
- **H6_external_review**: BLOCKED

## Evidence

- Bundle: <https://clawx.click/evidence/e469-ebq-experiment-queue-2026-11-28/>
- Auditor: `verify_ebq_offline.py` (re-derives every order, spend and metric for all seven arms from the salts, plus
  every signed queue entry and declaration check)
- Generated: 2026-11-28T20:54:41Z

## Limits

- Constructed queue with 240 deterministic experiments and a 200-unit capacity.
- Values are drawn from the salt; only one agent lies, and it lies maximally on every item.
- 'Verified value' is an upper bound that uses ground truth and is not a deployable policy.
- One fair policy family (DRR quantum 4, WFQ weight 1); other quanta and weights are not tested.
- Two salts on one host; the auditor re-derives every order, spend and metric.
- External reviewer NOT OBTAINED; not general RSI, not AGI.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
