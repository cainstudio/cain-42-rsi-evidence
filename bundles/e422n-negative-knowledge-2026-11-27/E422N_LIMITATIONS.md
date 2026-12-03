# E422-N Limitations

- Constructed microcosm: 3-term DNF over 8 boolean features, 96 candidates, 4 disjoint 64-row shards.
- Deterministic agents with study-derived Ed25519 keys; NOT LLM agents.
- The union of the four shards covers the 256-row input space, so isolated agents can also identify; the measured gain is EFFICIENCY, not capability.
- The Byzantine insider is a declared weak adversary (one false counterexample + one false success), not an optimal adversary.
- Witness re-audit observes the row label directly; a deployment needs an independent oracle.
- One host, one SQLite file; tenant isolation is a query boundary.
- 0 model calls; external reviewer NOT OBTAINED; no third-party audit.
- Not general RSI; AGI NOT ESTABLISHED.

- The preregistered cost unit counts one candidate-shard evaluation as 1 and one witness re-audit as 1;
  measured in **row reads**, a re-audit adds about 0.5% (1420 / 294912), but the registered gate is the
  one used above and H4 is reported NOT_SUPPORTED.
- The poison is one false counterexample plus one false success from a declared insider; not optimal.
- No external reviewer; no third-party audit; not general RSI.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
