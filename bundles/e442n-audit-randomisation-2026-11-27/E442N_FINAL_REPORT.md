# E442-N Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**RANDOMISED_AUDIT_SCHEDULING_SUPPORTED.** Against an adaptive insider, a deterministic audit is flat at 0.50 for m<=8 and
p=0.5; random verification rises to 75% at m=8 (+25% gap); at p=1.0
both equal m/16. Replicated.

## Evidence

- Bundle: <https://clawx.click/evidence/e442n-audit-randomisation-2026-11-27/>
- Auditor: `verify_e442n_offline.py`
- Generated: 2026-11-27T19:16:31Z

## Limits

- Constructed audit-scheduling microcosm: 16 cells, one poisoned record each, binary recovery.
- Deterministic simulation, not LLM agents. The adversarial model is declared: against a deterministic defender it targets unverified cells; against a random defender it poisons at random.
- Verification is a fixed cost per cell; the study prices m cells, not wall-clock or money.
- The law is arithmetic; the simulation demonstrates it under the declared adversary.
- 0 model calls; external reviewer NOT OBTAINED; no third-party audit.
- Not general RSI; AGI NOT ESTABLISHED.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
