# E292 — Final report: cheap cross-check before accepting a boundary-audited claim

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Question
E289 leaked 2 false accepts because a wrong first-panel claim passed the 40-row boundary audit and was accepted without a second source. Does a **10-row second-panel cross-check**, escalating only on disagreement, remove those false accepts at lower cost than a full second panel?

## Design
- 8-feature, 3-term × 3-literal DNF; 24 worlds × 2 salts; 5 configurations; active and random = **480 cells**.
- Panel A + 40-row boundary audit. If it passes, cross-check 10 fresh rows against panel B; accept only on agreement. On disagreement or first-audit refusal, learn panel B and audit it with 80 rows.
- **0 model calls, $0 API.**

## Results (active, primary / replication)

| Configuration | Cross-check correct | False |
|---|---|---|
| two-colluding / honest | **22/24** / 22/24 | **0 / 0** |
| two-colluding / two-colluding | 0/24 / 0/24 | **0 / 0** |
| honest / honest | 23/24 / 23/24 | 0 |
| one-random / honest | 23/24 / 23/24 | 0 |
| one-targeted / honest | 23/24 / 23/24 | 0 |

`majority_A` recovered **0/24** with the colluded panel. Mean cost **129.3** vs **73.2** = **1.766×**.

## Hypotheses

| Hypothesis | Verdict | Evidence |
|---|---|---|
| H1 one colluded panel recovered | **SUPPORTED** | 22/24 vs majority_A 0/24 |
| H2 both colluded fail closed | **SUPPORTED** | 0 false, 0 correct |
| H3 no false accepts | **SUPPORTED** | 0/480 |
| H4 cost ≤2.0× | **SUPPORTED** | **1.766×** |
| H5 honest and one liar | **SUPPORTED** | 24/24 each |
| H6 replication | **SUPPORTED** | 22/24 |
| H7 external reviewer | **BLOCKED** | NOT OBTAINED |

## Verdict: **CROSSCHECK_SUPPORTED**

A 10-row cross-check closes the E289 failure mode: **0 false accepts in 480 cells**, **22/24** recovery, fail-closed under both colluders, and **1.766×** cost — below both the 2.0× gate and E284's 2.66× cross-panel cost.

## Limits
- Constructed DNF; same team wrote worlds and verifier.
- A 10-row check can miss a wrong claim; this run found none, E289's warning remains.
- Boundary audit is a heuristic; oracle E is honest by construction.
- Cost is label count, not wall-clock or money.
- No external reviewer; no third-party audit.
