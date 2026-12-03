# E404-M — the remembered best is a hypothesis

**Verdict:** `NOT_SUPPORTED` · **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

Four OS-process agents shared one signed, hash-chained memory for five generations of bounded strategy experiments. The oracle panel was honest for generations 1-2 and silently changed to one Byzantine liar for generations 3-5.

## Hypotheses

- **H1_remembered_champion_stales_under_drift** — NOT_SUPPORTED
- **H2_lease_recovers_after_drift** — NOT_SUPPORTED
- **H3_stale_score_is_the_mechanism** — SUPPORTED
- **H4_no_false_accepts_in_any_arm** — NOT_SUPPORTED
- **H5_lease_cost_is_bounded_and_pays_nothing_when_stable** — SUPPORTED
- **H6_memory_integrity_isolation_and_no_authority** — SUPPORTED
- **H7_replication_both_salts** — NOT_SUPPORTED
- **H8_external_review** — BLOCKED

## Series (sealed correct per generation)

| run | g1 | g2 | g3 | g4 | g5 |
|---|---|---|---|---|---|
| primary · PERMANENT · drift | 2.00 | 1.50 | 1.50 | 2.00 | 1.75 |
| primary · LEASE · drift | 2.00 | 1.75 | 1.50 | 2.00 | 2.00 |
| primary · ISOLATED · drift | 2.00 | 1.75 | 0.75 | 1.25 | 1.50 |
| primary · PERMANENT · static | 2.00 | 1.75 | 1.50 | 2.00 | 2.00 |
| primary · LEASE · static | 2.00 | 1.50 | 1.50 | 1.75 | 1.75 |
| replication · PERMANENT · drift | 2.00 | 2.00 | 1.75 | 1.00 | 2.00 |
| replication · LEASE · drift | 2.00 | 2.00 | 1.00 | 1.75 | 1.25 |
| replication · ISOLATED · drift | 2.00 | 2.00 | 1.25 | 1.00 | 1.50 |
| replication · PERMANENT · static | 1.75 | 2.00 | 1.50 | 1.00 | 2.00 |
| replication · LEASE · static | 1.75 | 2.00 | 1.75 | 2.00 | 1.00 |

## What happened (honest reading)

The preregistered hazard was **not exercised**. The colony's remembered champion was a robust `agree2`/`majority` procedure, not the fragile `single` procedure that the one-liar drift invalidates, so PERMANENT did not collapse. The stale-score gap H3 is supported ({'primary': {'first_post_gap': 2.5, 'post_gap': 2.25}, 'replication': {'first_post_gap': 2.25, 'post_gap': 2.4167}}), which is the mechanism, but the drift did not hit the remembered winner.

The shared memory did not hurt: PERMANENT stayed at or above the isolated control after the drift. LEASE did not help on the replication salt, where its small lease sample refused a champion that was in fact still working, and re-exploration cost it liveness.

The four false accepts (H4) occurred in the ISOLATED control and in a static control, not in a drifted memory arm; they are the published E281 learner's sampled-audit limit. Memory integrity, isolation and the no-authority invariant all held.

## Next

E405-M is the preregistered follow-up: it constructs the precondition (a restricted single-vs-majority space, a single-only colony prior, and a development set the cheap procedure actually solved) so the drift necessarily breaks the remembered champion.

## Limits

- Constructed exact-DNF worlds and the published E281 exact-cover learner; not an external benchmark.
- The strategy space is small and designed (72 configurations); a mutation is a parameter change, not generated source.
- The drift is a designed one-lier Byzantine panel switch announced to no agent; other drift kinds are not tested.
- Agents are four real OS processes on one host sharing one SQLite file (WAL); not a multi-host or network boundary.
- Memory signing keys are derived from a study seed; real identity/KMS is not solved.
- The sealed measurement uses two fresh worlds per agent-generation; it is a measurement, not a third-party audit.
- 0 model calls, 0 API; same team wrote the worlds, learner, memory and verifier; external reviewer NOT OBTAINED.
- AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL. This is a bounded capability result, not general RSI.
