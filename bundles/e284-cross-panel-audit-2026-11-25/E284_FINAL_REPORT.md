# E284 — Final report: cross-panel Byzantine-oracle identification with an independent audit

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Question
E281 showed a 2-of-3 quorum cannot outvote two colluders. Can a **second panel** plus an audit oracle **outside both panels** recover when one panel is fully colluded — and still fail closed when both are?

## Design
- 8-feature, 3-term × 3-literal exact-length DNF; 24 sealed worlds × 2 salts.
- Two panels A and B, each 3 oracles; 5 configurations: honest/honest, one-random/honest, two-colluding/honest, two-colluding/two-colluding, one-targeted/honest.
- Arms: `single_A`, `majority_A`, `cross_no_audit` (accept only exact agreement, no audit), `cross_audit` (audit each claim on 40 fresh rows with independent oracle E; accept one audited claim; two different audited claims are a conflict).
- 480 cells, 1,920 arm decisions. **0 model calls, $0 API.**

## Results (active policy, primary / replication)

| Configuration | cross_audit correct | cross_audit false | majority_A correct |
|---|---|---|---|
| two-colluding / honest | **21/24** / 23/24 | **0** / 0 | **0/24** |
| two-colluding / two-colluding | 0/24 / 0/24 | **0** / 0 | 0/24 |
| honest / honest | 21/24 / 23/24 | 0 / 0 | 0/24 |
| one-random / honest | 21/24 / 23/24 | 0 / 0 | 0/24 |
| one-targeted / honest | 21/24 / 23/24 | 0 / 0 | 0/24 |

`cross_no_audit` leaks **15 false accepts** (the deliberately unsafe shortcut). Every **audited** arm has **0 false accepts**.

## Hypotheses

| Hypothesis | Verdict | Evidence |
|---|---|---|
| H1 one colluded panel recovered | **SUPPORTED** | 21/24 vs majority_A 0/24 |
| H2 both colluded fail closed | **SUPPORTED** | 0 false, 0 correct |
| H3 honest baseline | **SUPPORTED** | 21/24 |
| H4 one liar recovered | **SUPPORTED** | 21/24 |
| H5 zero false accepts (all arms) | **NOT_SUPPORTED** | 15, all from the unsafe `cross_no_audit` control; audited arms 0 |
| H6 cost ≤2.5× | **NOT_SUPPORTED** | 174.3 vs 65.5 labels = **2.661×** |
| H7 replication | **SUPPORTED** | 23/24 and 23/24 |
| H8 external reviewer | **BLOCKED** | NOT OBTAINED |

## Verdict: **NOT_SUPPORTED** (pre-registered rule)

The **formal** verdict is negative because the all-arm H5 gate includes a control that is designed not to audit, and the cost gate missed by 0.16×. The **substantive** result is strong and should not be hidden: the audited cross-panel arm recovered **21/24** when one panel was fully colluded, **0/24** when both were, and **0 false accepts** in every audited decision.

## Limits
- Constructed DNF; same team wrote worlds, panels, learner and verifier.
- The colluders are hash-selected, not optimal; the targeted liar covers boundary rows only.
- Oracle E is honest by construction; a real deployment needs a verifier outside the panel.
- The cross-panel arm reads two panels and 80 audit rows; it is not label-cheap (2.66×).
- No external reviewer; no third-party audit; self-generated key.
