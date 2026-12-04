# E320 — Final report: deferred anchor allocation

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: NOT_SUPPORTED.** E308 showed a fixed anchor pool beats a cumulative
rate cap at 5%. E320 asks *when* the pool should be spent: immediately on every tie (`POOL`) or
deferred until the surviving rule set is at most 16 (`DEFER`), at the same pool size.

## Budget curves (two-decoy claims, primary / replication)

| arm | primary | replication | anchor rate | primary fail-closed |
|---|---|---|---|---|
| ALWAYS | **30/32** | 32/32 | 6.760% | 4 |
| POOL10 | **30/32** | 31/32 | 6.480% | 4 |
| DEFER10 | **29/32** | 32/32 | 5.060% | 5 |
| POOL05 | **26/32** | 28/32 | 4.920% | 8 |
| DEFER05 | **28/32** | 30/32 | 4.420% | 6 |
| NONE | **0/32** | 0/32 | 0.000% | 34 |

`POOL05` / `POOL10` pay every tie until the fixed pool (5 or 10 anchors) is spent.
`DEFER05` / `DEFER10` hold the same pool until the surviving rule set is at most 16.
`NONE` never anchors; `ALWAYS` has no cap.

## All-claim liveness

| arm | accepted correct | fail-closed | claims |
|---|---|---|---|
| ALWAYS | 124/128 | 4 | 128 |
| POOL10 | 123/128 | 5 | 128 |
| DEFER10 | 123/128 | 5 | 128 |
| POOL05 | 116/128 | 12 | 128 |
| DEFER05 | 120/128 | 8 | 128 |
| NONE | 62/128 | 66 | 128 |

## Hypotheses

| Hypothesis | Verdict |
|---|---|
| H1_defer_beats_pool05 | **SUPPORTED** |
| H2_defer10_ge_pool10 | **NOT_SUPPORTED** |
| H3_defer05_near_full | **SUPPORTED** |
| H4_no_false | **SUPPORTED** |
| H5_replication | **SUPPORTED** |
| H6_none_safe_not_live | **SUPPORTED** |
| H7_external_review | **BLOCKED** |

## What the run shows

1. **Deferral helps a tight pool and hurts a loose one.** At the same 5% pool, DEFER05
   recovered 28/32 primary two-decoy rules versus POOL05's
   26/32 (replication 30/32
   vs 28/32), and 28 >= the 90%-of-ALWAYS gate (27). At 10%,
   DEFER10 recovered 29/32 versus POOL10's
   30/32 (replication 32/32
   vs 31/32). The 10% hypothesis failed, so the combined
   claim is NOT_SUPPORTED.
2. **At 10% both schedules are near-full.** POOL10 30/32,
   DEFER10 29/32: pool size dominates the schedule.
3. **Exactness was never traded.** Every budget arm accepted 0 wrong rules across 768 claims;
   a tie the policy will not pay for is skipped, never guessed.
4. **The result is a directional trade-off, not a free win.** Deferral is a better schedule
   when the pool is very tight and a worse one when the pool is generous. E307/E308 established
   the budget curve; E320 shows its shape depends on scheduling.

## Limits
- constructed exact-length DNF worlds; two grammars; one decoy mutation per world
- the decoy-preserving liar is a designed adversary, not an optimal one
- the anchor is truthful by construction; its cost is modelled as a query rate, not money
- the warm start is a bounded minimal-cover heuristic (cap 800), not a proof
- 8 worlds per grammar per panel per salt; 128 world-panel units; 768 claims
- a skipped tie is never a guessed label; cap or budget stops fail closed
- truth is used only for scoring and the reported truth-in-surviving-set check
- external reviewer NOT OBTAINED; same team wrote worlds, adversary, learner and verifier
- no third-party audit; no model call; no API spend; not general intelligence
