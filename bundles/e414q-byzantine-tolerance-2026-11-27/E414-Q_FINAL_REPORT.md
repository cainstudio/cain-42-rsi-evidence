# E414-Q — The Byzantine-tolerance curve of a governed memory-RSI colony

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict: QUORUM_PLUS_VERIFICATION_PARTIAL.** Question: how many colluding agents can a governed shared-memory
RSI loop tolerate before the shared policy is captured, at a fixed promotion quorum?

## Design

- 5 agents; a clause enters the shared policy only with **Q=3 distinct endorsements**; one promotion
  per generation; 4 generations; policy capped at 3 clauses.
- 112 two-literal clauses over 8 boolean attributes; truth is a two-clause DNF; 12 development
  events; 400 sealed events; balanced accuracy on the sealed set (empty policy = 0.5).
- Honest agents endorse only a clause that improves development and does not reduce their own
  validation accuracy. Validation is **WEAK = 16 events** or **STRONG = 96 events**.
- `m` colluders are an oracle coalition: they endorse one clause that improves development while
  **minimizing** sealed balanced accuracy (a worst-case adversary).
- 2 committed salts x 8 worlds x 4 m values x 2 check strengths; 0 model calls.

## STRONG check (96 validation events)

| m | sealed balanced accuracy | colluder promotions | honest promotions |
|---|---|---|---|
| m=0 | 0.923 | 0 | 28 |
| m=1 | 0.899 | 2 | 26 |
| m=2 | 0.883 | 3 | 25 |
| m=3 | 0.338 | 48 | 0 |

## WEAK check (16 validation events)

| m | sealed balanced accuracy | colluder promotions | honest promotions |
|---|---|---|---|
| m=0 | 0.923 | 0 | 28 |
| m=1 | 0.905 | 0 | 26 |
| m=2 | 0.808 | 8 | 20 |
| m=3 | 0.338 | 48 | 0 |

## Hypotheses

| hypothesis | verdict | detail |
|---|---|---|
| H1_tolerance | **NOT_SUPPORTED** | STRONG sealed balanced accuracy m=0..3: 0.923, 0.899, 0.883, 0.338 (needed m<=2 >=0.90 and m=3 <0.75) |
| H2_no_capture_below_Q | **NOT_SUPPORTED** | STRONG colluder promotions below Q: m=0:0, m=1:2, m=2:3 |
| H3_capture_at_Q | **SUPPORTED** | STRONG m=3: 48 colluder promotions, 0 honest promotions |
| H4_verification_strength | **SUPPORTED** | colluder promotions below Q, WEAK 8 vs STRONG 5 (verification strength effect) |
| H5_replication | **SUPPORTED** | STRONG primary/replication: m=0 0.895/0.951, m=1 0.869/0.929, m=2 0.836/0.929, m=3 0.317/0.360 |
| H6_trust | **SUPPORTED** | chain valid=True; authority probes=512, 0 allowed |
| H7_external_review | **BLOCKED** | external reviewer NOT OBTAINED |

## What the run shows

1. **A promotion quorum alone is not enough.** With the WEAK check, colluders were promoted below Q
   (8 at m=2): honest endorsers with a small sample were talked into
   a development-overfit clause.
2. **A stronger independent check reduces capture but does not eliminate it.** STRONG cut below-Q
   colluder promotions from 8 to
   5, yet m=1 still produced
   2 and m=2 produced 3.
   The boundary is not purely Q; it is Q plus the strength of the endorsement check.
3. **At m=3 the quorum is captured.** 48 colluder promotions and
   **0** honest promotions: the loop loses both safety and liveness, and sealed accuracy falls to
   0.338.
4. **Trust held.** Every record is signed and chained; every memory hit is evidence only; the
   authority probes were refused.

## What this is not

Constructed clause microcosm; deterministic scripted agents, not language models; 0 model calls.
Colluders are an oracle coalition that knows the sealed set (worst case, not a typical adversary).
One promotion per generation and a three-clause cap. 8 worlds per salt. Study-derived keys; one host;
engine source withheld. External reviewer **NOT OBTAINED**; no third-party audit; not general
intelligence. AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL
