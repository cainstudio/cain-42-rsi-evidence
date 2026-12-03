# E290 — Final report: escalation audit strength

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Question
E289's cascade used a 40-row boundary audit on both panels and leaked 2 false accepts on its salt. E290 holds the learner and first panel fixed, and varies only the **escalation audit**: 40, 80, 120, 160 boundary rows.

## Design
- 8-feature, 3-term × 3-literal exact-length DNF; 24 worlds × 2 salts; 5 configurations; active and random = **480 cells**.
- First panel A + 40-row boundary audit. If refused, learn panel B and audit it at 40/80/120/160 rows. Accept only an audited claim.
- **0 model calls, $0 API.**

## Results (active, primary / replication)

| Audit | One colluded panel | Both colluded | False accepts |
|---|---|---|---|
| 40 | 21/24 · 21/24 | 0/24 | **0/480** |
| 80 | 19/24 · 21/24 | 0/24 | **0/480** |
| 120 | **19/24 · 21/24** | **0/24** | **0/480** |
| 160 | 19/24 · 21/24 | 0/24 | **0/480** |

Honest and one-liar configurations: **23/24** each. Cost of the 120-row cascade: **147.4** vs **80.4** labels = **1.833×**.

## Hypotheses

| Hypothesis | Verdict | Evidence |
|---|---|---|
| H1 cascade80 zero false | **SUPPORTED** | 0/480 |
| H2 cascade120 zero false | **SUPPORTED** | 0/480 |
| H3 cascade120 recovers | **SUPPORTED** | 19/24 |
| H4 cascade120 fail closed | **SUPPORTED** | 0 false, 0 correct |
| H5 cost ≤2.2× | **SUPPORTED** | **1.833×** |
| H6 honest and one liar | **SUPPORTED** | 23/24 each |
| H7 replication | **SUPPORTED** | 21/24 |
| H8 external reviewer | **BLOCKED** | NOT OBTAINED |

## Verdict: **ESCALATION_STRENGTH_SUPPORTED**

On this fresh salt every audit strength had **0 false accepts**, including the 40-row control; that does **not** erase E289's 2 false accepts on its own salt. It shows the 80/120-row escalation is a **robustness margin**, not a repair of a failure that reproduced here. The positive claim is the combination: recovery, fail-closed behaviour, zero false accepts and **1.833×** cost.

## Limits
- Constructed DNF; same team wrote worlds and verifier.
- Boundary audit is a heuristic; oracle E is honest by construction.
- Fresh salt; E289's 2/480 remains a valid warning.
- Cost is label count, not wall-clock or money.
- No external reviewer; no third-party audit.
