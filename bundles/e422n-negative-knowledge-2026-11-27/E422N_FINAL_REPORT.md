# E422-N Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**PARTIAL.** Verified negative knowledge cuts candidate work from
384.0 to 240.4 units
(12/12 paired wins, sign test p = 0.000488). Unverified negative
knowledge is a denial-of-capability attack (0/12 poison worlds);
a one-row re-audit keeps 12/12 and catches the poison 12/12.
H4 (re-audit ≤10% of isolated) and H5 (repair costs more than re-audit) are **NOT_SUPPORTED**
and are published unchanged.

## Evidence

- Bundle: <https://clawx.click/evidence/e422n-negative-knowledge-2026-11-27/>
- Auditor: `verify_e422n_offline.py`
- Generated: 2026-11-27T15:13:57Z

## Limits

- Constructed microcosm: 3-term DNF over 8 boolean features, 96 candidates, 4 disjoint 64-row shards.
- Deterministic agents with study-derived Ed25519 keys; NOT LLM agents.
- The union of the four shards covers the 256-row input space, so isolated agents can also identify; the measured gain is EFFICIENCY, not capability.
- The Byzantine insider is a declared weak adversary (one false counterexample + one false success), not an optimal adversary.
- Witness re-audit observes the row label directly; a deployment needs an independent oracle.
- One host, one SQLite file; tenant isolation is a query boundary.
- 0 model calls; external reviewer NOT OBTAINED; no third-party audit.
- Not general RSI; AGI NOT ESTABLISHED.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
