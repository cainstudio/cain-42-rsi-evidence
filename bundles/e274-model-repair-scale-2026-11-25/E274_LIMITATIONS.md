# E274 — Limitations

- 90 sealed variants are single AST mutations of 10 known families; not an external benchmark.
- The suite is saturated at ~99% for both haiku and sonnet, so it cannot rank frontier models.
- Same team wrote correct solutions, mutations and hidden tests; hidden tests are in-repo.
- Model-written source and variant source are withheld; public verification is record-level.
- Three guard failures (one MAX_TOKENS, two syntax) — no unsafe imports or calls.
- Opus on 60 tasks is exploratory.
- No external reviewer; estimated costs, not provider billing.
