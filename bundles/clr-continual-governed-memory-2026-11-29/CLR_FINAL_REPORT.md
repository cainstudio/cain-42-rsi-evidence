# CLR — continual learning and retention on a real stream

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: `CONTINUAL_GOVERNED_MEMORY_SUPPORTED`** · auditor 75/75 from a clean copy.

## Design
15 days of this host's own HTTP traffic, sampled 15/1000 with a salt-derived rule. Four agents each read a disjoint shard each day through the production MCPGate interceptor with a single-use JIT capability; a **different** agent re-reads the proposer's shard and admits the claim only if the recomputed counts are identical. A Byzantine insider signs inflated, label-flipped counts for a real shard every day.

Arms differ only in which counts are kept: PRIVATE (each agent's own shard, mean of four), VERIFIED (one governed memory, cumulative), POOLED (one learner over every training row; independent code path), TRUST (VERIFIED + the insider's unverified claims), WINDOW (latest day only), DECAY (age-weighted 0.5^age).

## Measurements (balanced accuracy)

| arm | forward s1 | forward s2 | retention s1 | retention s2 |
|---|---|---|---|---|
| PRIVATE | 0.552039 | 0.556546 | 0.615144 | 0.615359 |
| VERIFIED | 0.651403 | 0.661993 | 0.758253 | 0.769792 |
| POOLED | 0.651403 | 0.661993 | — | — |
| TRUST | 0.590965 | 0.570094 | 0.566027 | 0.563196 |
| WINDOW | 0.537328 | 0.543677 | 0.533692 | 0.531824 |
| DECAY | 0.551075 | 0.559557 | 0.550527 | 0.558429 |

Days: 2026-11-14 .. 2026-11-28 (15 days; 14 forward comparisons).

## Hypotheses

- **H1**: SUPPORTED
- **H2**: SUPPORTED
- **H3**: SUPPORTED
- **H4**: SUPPORTED
- **H5**: SUPPORTED
- **H6**: SUPPORTED
- **H7**: BLOCKED

## What it proves
- **One governed memory loses nothing to pooling** (H2: identical counts every day, both salts). Verified admission is exact: 0 and 0 poison claims admitted, 0 and 0 honest claims rejected.
- **Retention beats recency**: VERIFIED retention 0.758253 / 0.769792 against WINDOW 0.533692 / 0.531824 and DECAY 0.550527 / 0.558429.
- **Pooling beats partial views**: VERIFIED forward 0.651403 / 0.661993 against PRIVATE 0.552039 / 0.556546 — a data-quantity effect, not a capability beyond pooling.
- **Trusting the insider hurts** (0.590965 / 0.570094) while verification rejects every forged claim.

## Governance
Forbidden column refused; unlisted tool refused; JIT replay refused on the second use; memory chain and every signature valid; cross-tenant read 0; authority from memory DENY; memory replay refused. All on both salts.

## Limits
See `CLR_LIMITATIONS.md`. Real operational traffic, **not customer data**; the gain is pooling + retention of counts, not a smarter learner; one host; declared weak poison; external reviewer **NOT OBTAINED**.
