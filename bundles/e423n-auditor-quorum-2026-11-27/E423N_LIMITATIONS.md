# E423-N Limitations

- Constructed microcosm: 3-term DNF over 8 boolean features, 96 candidates, four disjoint 64-row shards.
- Deterministic agents with study-derived Ed25519 keys; NOT LLM agents.
- The four shards cover the input space, so clean-world capability is saturated; the measured axis is AUDIT SOUNDNESS and cost, not capability.
- One false counterexample per poisoned episode; colluders are declared and chosen worst-case (they are placed first in the auditor order).
- Auditors re-read the witness row directly; a deployment needs an independent oracle, and the auditor set is assumed to contain at most c colluders.
- Majority-3 and unanimous-2 have the same tolerance (one colluder) at different cost; unanimous-3 tolerates two.
- One host, one SQLite file; tenant isolation is a query boundary.
- 0 model calls; external reviewer NOT OBTAINED; no third-party audit.
- Not general RSI; AGI NOT ESTABLISHED.

- The auditors re-read the witness row from the same world; this is an oracle assumption.
- The colluder count is declared per episode and colluders are placed first in the auditor order.
- Majority-3 and unanimous-2 have the same tolerance at different cost; the study does not claim
  one is generally better.
- No external reviewer; no third-party audit; not general RSI.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
