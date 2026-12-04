# E308 — Final report: anchor budget scheduling

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: NOT_SUPPORTED.** The pool beat the rate cap at 5% but missed the preregistered 90%-of-ALWAYS near-full gate (27/32 vs 28.8 needed). E307 capped the anchor **rate** (anchors below a
fraction of labels used), which is very tight at the start: after 20 seed labels a 5% rate
allows one anchor. E308 compares it with a fixed **total pool** of the same fraction,
spendable at any time. On primary two-decoy claims: **ALWAYS 32/32 · POOL10 31/32 · RATE10 31/32 · POOL05 27/32 · RATE05 23/32 · NONE 0/32**. Replication:
**ALWAYS 32/32 · POOL10 32/32 · RATE10 32/32 · POOL05 29/32 · RATE05 19/32 · NONE 0/32**. Across **768 claims**, the budget arms accepted **0** wrong rules.

## Budget curves (two-decoy claims, primary / replication)

| arm | primary | replication | anchor rate | primary fail-closed |
|---|---|---|---|---|
| ALWAYS | **32/32** | 32/32 | 7.370% | 0 |
| POOL10 | **31/32** | 32/32 | 6.840% | 1 |
| RATE10 | **31/32** | 32/32 | 4.570% | 1 |
| POOL05 | **27/32** | 29/32 | 5.060% | 5 |
| RATE05 | **23/32** | 19/32 | 2.640% | 9 |
| NONE | **0/32** | 0/32 | 0.000% | 32 |

`RATE05` / `RATE10` are E307's cumulative rate caps. `POOL05` / `POOL10` allow
floor(0.05 x 100)=5 or 10 anchors in total, at any time. `NONE` never anchors.

## All-claim liveness

| arm | accepted correct | fail-closed | claims |
|---|---|---|---|
| ALWAYS | 128/128 | 0 | 128 |
| POOL10 | 127/128 | 1 | 128 |
| RATE10 | 127/128 | 1 | 128 |
| POOL05 | 120/128 | 8 | 128 |
| RATE05 | 106/128 | 22 | 128 |
| NONE | 64/128 | 64 | 128 |

## Hypotheses

| Hypothesis | Verdict |
|---|---|
| H1_pool_beats_rate05 | **SUPPORTED** |
| H2_pool05_near_full | **NOT_SUPPORTED** |
| H3_pool10_ge_rate10 | **SUPPORTED** |
| H4_no_false | **SUPPORTED** |
| H5_replication | **SUPPORTED** |
| H6_none_safe_not_live | **SUPPORTED** |
| H7_external_review | **BLOCKED** |

## What the run shows

1. **A fixed pool beats a tight early rate, but 5% is not near-full.** At the same 5%
   fractional cost, POOL05 recovered 27/32 primary
   two-decoy rules versus RATE05's 23/32 (all claims:
   120/128 vs 106/128, replication 29/32 vs 19/32). It did not reach the preregistered
   90% of ALWAYS (needed 28.8/32), so H2 failed and the verdict is NOT_SUPPORTED.
2. **At 10% the two schedules meet.** POOL10 31/32 and
   RATE10 31/32: when the cap is loose enough, scheduling
   stops mattering.
3. **Exactness was never traded.** Every budget arm accepted 0 wrong rules; a tie the budget
   cannot pay for is skipped, never guessed.
4. **This is a resource-allocation result, not a new trust claim.** The panel, adversary and
   warm start are E303/E307; E308 only decides *when* the anchor budget is spent.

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
