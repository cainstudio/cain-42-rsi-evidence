# E438-N Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**POLICY_LEARNING_PARITY_WITH_POISON_BOUNDARY_SUPPORTED.** Solo regret 31448; shared 33932;
shared+verified 33932 (parity within 1.30×, H4 neutral); poisoned
706440 (≥5×, H2). Solo and verified final policy accuracy 100% (H3). Replicated.

## Evidence

- Bundle: <https://clawx.click/evidence/e438n-policy-learning-2026-11-27/>
- Auditor: `verify_e438n_offline.py`
- Generated: 2026-11-27T18:55:37Z

## Limits

- Constructed bandit microcosm: 5 policies, 16 fault cells, 8 blocks of 60 trials.
- Deterministic agents; not LLM agents. Utilities are the E433-N frontier values, not measured latency.
- At equal total trials, sharing is not a speed win: parallel exploration costs duplicate pulls.
- The poison is a declared insider claiming utility 5000 for trust1; not an optimal adversary.
- One host; 0 model calls; external reviewer NOT OBTAINED; no third-party audit.
- Not general RSI; AGI NOT ESTABLISHED.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
