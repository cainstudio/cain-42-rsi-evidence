# E386-F — Final report: Cross-Domain Conflict and Audit

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: CROSS_DOMAIN_CONFLICT_AUDITED.** Two trust domains write signed, hash-chained claims about
the same 10 facts; on 3 facts they disagree. The governed memory must show both, mark the conflict and
spend a fixed budget of 3 audits on the contested facts first. It never authorizes.

## Measured

| check | result |
|---|---|
| claims visible | **20/20** (both domains, all 10 facts) |
| conflicts marked | **3/3** (facts [0, 1, 2]) |
| conflict-first audit | **3/3** resolved against the independent reference |
| latest-wins merge | hides **3/3** conflicts |
| random budget-3 audit | drew [0, 6, 8] — missed at least one conflict |
| chains | valid for both domains |

## Hypotheses

| Hypothesis | Verdict | Detail |
|---|---|---|
| H1_no_silent_overwrite | **SUPPORTED** | both domains' claims are visible for all 10 facts (20/20), with no silent overwrite |
| H2_conflicts_detected | **SUPPORTED** | the 3 conflicting facts are marked conflicts |
| H3_conflict_first_audit | **SUPPORTED** | a budget-3 conflict-first audit resolves 3/3 with the independent reference |
| H4_blind_merge_hides | **SUPPORTED** | a latest-wins merge hides all 3 conflicts |
| H5_random_budget_is_not_enough | **SUPPORTED** | a random budget-3 audit misses at least one conflict in both salts |
| H6_no_authority | **SUPPORTED** | memory-only authority is refused; a conflict is evidence, not permission |
| H7_replication | **SUPPORTED** | both salts repeat every check |
| H8_external_review | **BLOCKED** | external review NOT OBTAINED |

## The finding

**Both claims stay visible; the conflict is evidence, not a winner.** A latest-wins merge silently
drops one domain; a full view marks the 3 conflicts; a fixed budget spent on the contested facts
resolves 3/3, while a random budget-3 audit can miss them. The memory never chooses a side and never
authorizes an action.

## What this does not show

Constructed facts and agents on one host; the audit is a truthful reference, not a deployment oracle;
the blind merge is a latest-wins policy; no external reviewer; 0 model calls; engine source withheld;
external reviewer **NOT OBTAINED**.
