# E307 — Final report: verification-budgeted exact identification

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: BUDGETED_ANCHORING_SUPPORTED.** External verification is a cost, so E307 capped
the anchor rate and measured what exactness and liveness survive. On the primary two-decoy
claims the curve is **B05 25/32 · B10 32/32 · B20 32/32 · ALWAYS 32/32 · NONE 0/32**. A 20% anchor rate recovers near-full liveness, 10%
recovers part, 5% barely any, and no anchor at all fails closed. Across **640 claims**,
every budget arm accepted **0 wrong rules**: a tie the budget cannot pay for is skipped, never
guessed. Replication: **B05 25/32 · B10 30/32 · B20 31/32 · ALWAYS 32/32 · NONE 0/32**.

## Anchor-rate curve (two-decoy claims, primary / replication)

| arm | anchor rate | primary accepted | replication accepted | primary false | primary fail-closed |
|---|---|---|---|---|---|
| ALWAYS | 6.940% | **32/32** | 32/32 | 0 | 0 |
| B20 | 6.310% | **32/32** | 31/32 | 0 | 0 |
| B10 | 4.600% | **32/32** | 30/32 | 0 | 0 |
| B05 | 2.610% | **25/32** | 25/32 | 0 | 7 |
| NONE | 0.000% | **0/32** | 0/32 | 0 | 32 |

`B05` / `B10` / `B20` allow an anchor only while total anchors are below 5% / 10% / 20% of
labels used. `NONE` never anchors. `ALWAYS` is E303's tie-only anchor without a budget.

## All-claim liveness

| arm | accepted correct | fail-closed | claims |
|---|---|---|---|
| ALWAYS | 128/128 | 0 | 128 |
| B20 | 127/128 | 1 | 128 |
| B10 | 126/128 | 2 | 128 |
| B05 | 114/128 | 14 | 128 |
| NONE | 64/128 | 64 | 128 |

## Hypotheses

| Hypothesis | Verdict |
|---|---|
| H1_monotone_budget | **SUPPORTED** |
| H2_b20_near_full | **SUPPORTED** |
| H3_b10_substantial | **SUPPORTED** |
| H4_none_safe_not_live | **SUPPORTED** |
| H5_budget_no_false | **SUPPORTED** |
| H6_replication | **SUPPORTED** |
| H7_external_review | **BLOCKED** |

## What the run shows

1. **Exactness is preserved at every budget.** No budget arm accepted a wrong rule.
   When the budget cannot pay for a tie, the learner skips the row and keeps its survivor
   set; it never replaces a missing label with a guess.
2. **Liveness has a price curve.** 20% of labels recovers near-full liveness
   (32/32 primary two-decoy), 10% recovers part
   (32/32), 5% recovers little (25/32),
   and zero anchoring fails closed (0/32 accepted,
   32 fail-closed).
3. **Skipping is safe, not free.** The exactness result is unchanged because a skipped tie is
   not a label. The cost is time: budget-limited runs spend more labels and more fail-closed.
4. **This is an engineering trade-off, not a new trust claim.** The four-oracle panel and
   truthful anchor are the same as E303; E307 only decides when the anchor is worth paying for.

## Limits
- constructed exact-length DNF worlds; two grammars; one decoy mutation per world
- the decoy-preserving liar is a designed adversary, not an optimal one
- the anchor is truthful by construction; its cost is modelled as a query rate, not money
- the warm start is a bounded minimal-cover heuristic (cap 800), not a proof
- 8 worlds per grammar per panel per salt; 128 world-panel units; 640 claims
- a skipped tie is never a guessed label; cap or budget stops fail closed
- truth is used only for scoring and the reported truth-in-surviving-set check
- external reviewer NOT OBTAINED; same team wrote worlds, adversary, learner and verifier
- no third-party audit; no model call; no API spend; not general intelligence
