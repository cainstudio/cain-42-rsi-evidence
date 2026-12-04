# E285 — Final report: deduplicated cross-panel audit

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Question
E284 accepted the cross-panel mechanism but missed its 2.5× cost gate because it audited both panel claims (80 rows) even when one panel had no claim or the claims were identical. Does auditing each **distinct** claim once preserve safety and recovery while cutting the label cost?

## Design
- E284 panel configurations, fresh salts, 24 worlds × 2 salts × 5 configurations × 2 policies = **480 cells**.
- Arms: `single_A`, `majority_A`, `audit_both` (80 audit rows), `dedup_audit` (one 40-row audit per distinct claim).
- Decision rule unchanged: every accepted claim passes outside oracle E; two different audited claims are refused. **0 model calls, $0 API.**

## Results (active, primary / replication)

| Configuration | dedup correct | dedup false |
|---|---|---|
| two-colluding / honest | **19/24** / 18/24 | 0 / 0 |
| two-colluding / two-colluding | 0/24 / 0/24 | **0 / 0** |
| honest / honest | 19/24 / 18/24 | 0 / 0 |
| one-random / honest | 19/24 / 18/24 | 0 / 0 |
| one-targeted / honest | 19/24 / 18/24 | 0 / 0 |

`majority_A` recovered **0/24** in the colluded-panel configuration. **0 false accepts in 480 dedup decisions.**

## Hypotheses

| Hypothesis | Verdict | Evidence |
|---|---|---|
| H1 one colluded panel recovered | **SUPPORTED** | 19/24 vs majority_A 0/24 |
| H2 both colluded fail closed | **SUPPORTED** | 0 false, 0 correct |
| H3 no false accepts | **SUPPORTED** | 0/480 |
| H4 cost ≤2.5× | **NOT_SUPPORTED** | 147.9 vs 53.7 = **2.755×** |
| H5 honest baseline ≥20/24 | **NOT_SUPPORTED** | **19/24** — one short |
| H6 replication ≥18/24 | **SUPPORTED** | 18/24 |
| H7 dedup saves ≥20% | **NOT_SUPPORTED** | 147.9 vs 162.9 = **9.2%** |
| H8 external reviewer | **BLOCKED** | NOT OBTAINED |

## Verdict: **PARTIAL**

Deduplication preserved the safety and recovery result and removed **0** false accepts, but it saved only **9.2%** because the two-panel learning cost dominates; the total remains **2.755×** the single panel. The honest baseline also landed one world short of 20/24. The correct next move is to remove a panel, not to shave audit rows.

## Limits
- Constructed DNF; same team wrote worlds and verifier.
- Hash-selected colluders; oracle E is honest by construction.
- Cost is label count, not wall-clock or money.
- No external reviewer; no third-party audit.
