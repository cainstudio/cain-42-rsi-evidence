# E289 — Final report: boundary-audit cascade

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Question
E286 found a 40-row boundary audit removes false accepts for one panel. E284 found a second panel recovers when one panel is colluded, but costs 2.66×. Does a **cascade** — one panel + boundary audit first, second panel only on refusal — keep recovery and zero false accepts at lower average cost?

## Design
- 8-feature, 3-term × 3-literal exact-length DNF; 24 worlds × 2 salts; 5 panel configurations; active and random policies = **480 cells**.
- First: panel A, 40-row boundary audit (`b40`). If it refuses, learn panel B and audit it with `b40`; accept only an audited claim.
- 0 model calls, $0 API.

## Results (active, primary / replication)

| Configuration | Cascade correct | Cascade false | Escalated |
|---|---|---|---|
| two-colluding / honest | **21/24** / 23/24 | **1 / 0** | yes |
| two-colluding / two-colluding | 0/24 / 0/24 | 0 / 0 | yes |
| honest / honest | 24/24 / 24/24 | 0 / 0 | no |
| one-random / honest | 24/24 / 24/24 | 0 / 0 | no |
| one-targeted / honest | 24/24 / 24/24 | 0 / 0 | no |

`majority_A` recovered **0/24** in the colluded-panel configuration. Cascade mean labels **106.8** vs **74.1** for `majority_A` = **1.441×**.

## Hypotheses

| Hypothesis | Verdict | Evidence |
|---|---|---|
| H1 one colluded panel recovered | **SUPPORTED** | 21/24 vs majority_A 0/24 |
| H2 both colluded fail closed | **SUPPORTED** | 0 false, 0 correct |
| H3 no false accepts | **NOT_SUPPORTED** | **2/480**, both in primary two-colluding/honest world 15; the 40-row boundary audit accepted one wrong honest-panel claim under both policies |
| H4 cost ≤2.3× | **SUPPORTED** | **1.441×** |
| H5 honest and one liar ≥20 | **SUPPORTED** | 24/24 each |
| H6 replication | **SUPPORTED** | 23/24 |
| H7 external reviewer | **BLOCKED** | NOT OBTAINED |

## Verdict: **NOT_SUPPORTED** (pre-registered rule)

The cascade is **cheaper than cross-panel** (1.441× vs 2.66×) and recovers **21/24** with one colluded panel, but the 40-row boundary audit is not strong enough: it accepted **2 wrong claims** in 480 cells. The cost result is good; the safety gate fails.

## Next step
On escalation, raise the audit to 80/120 rows or require cross-panel agreement for the escalated claim. Do not lower the H3 gate.

## Limits
- Constructed DNF; same team wrote worlds and verifier.
- 40-row boundary audit is a heuristic; oracle E is honest by construction.
- Cost is label count, not wall-clock or money.
- No external reviewer; no third-party audit.
