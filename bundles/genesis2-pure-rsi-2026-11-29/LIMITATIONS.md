# GENESIS-2 — limitations

- **Constructed microcosm.** Exact 2-term DNF over 7 bits is a controlled instrument, not an external benchmark
  and not evidence about open-world intelligence.
- **Operator-authored space.** The six-policy space, the five-move grammar and the meta-strategy list were written
  by the team. GENESIS-2 tests *selection and revision inside a declared space*; it does not test invention of a new
  search language.
- **Two salts, three lineages, one host.** This is replication across committed salts, not an independent external
  reproduction. Independent reproductions: **0**.
- **Record-level public verification.** The bundle ships the record and a standalone verifier; it does not ship the
  engine, so the public verifier re-derives the hypotheses and re-verifies signatures/chains rather than re-running
  the search.
- **The endpoint is exact.** A rule that is 127/128 correct scores zero. This makes the task hard and the search
  noisy; a partial-credit endpoint would change the numbers.
- **H1 and H2 failed on fresh salts.** The earlier exploratory run (different evaluation seeds) was discarded before
  publication as confounded. The published negative is the result.
- **H5 is not causal.** The rule-library delta is a small-sample association; the ablation removes both the library
  and its seeding effects.
- **No model, no weights.** 0 model calls, $0 API, 0 weight updates. Nothing here is neural.
- **A signature is integrity, not truth.** The chain proves the record was not edited after signing; it does not
  prove the claims about the world.

Status: **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**.
