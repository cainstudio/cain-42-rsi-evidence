# E387-F — Final report: The Fallible Conflict Auditor

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: FALLIBLE_CONFLICT_AUDIT_QUORUM_SUPPORTED.** E386-F resolved cross-domain conflicts with a truthful
auditor. E387-F makes the auditor fallible: it shares domain B's value on the three contested facts.

| audit source | correct | wrong |
|---|---|---|
| TRUTH | **3/3** | 0 |
| B_BIASED | 0/3 | **3/3** |
| MAJ3 (truth,truth,B) | **3/3** | 0 |
| B3 (B,B,B) | 0/3 | **3/3** |

## Hypotheses

| Hypothesis | Verdict | Detail |
|---|---|---|
| H1_truthful_audit | **SUPPORTED** | TRUTH resolves 3/3 correctly, 0 wrong |
| H2_biased_audit_inverts | **SUPPORTED** | B_BIASED resolves 0/3 correctly and 3/3 wrongly |
| H3_two_of_three_absorbs | **SUPPORTED** | MAJ3 (truth,truth,B) resolves 3/3 correctly, 0 wrong |
| H4_three_biased_inverts | **SUPPORTED** | B3 (B,B,B) resolves 0/3 correctly and 3/3 wrongly |
| H5_conflict_selection | **SUPPORTED** | every policy selects the same 3 contested facts |
| H6_no_authority | **SUPPORTED** | a conflict resolution is evidence, never permission |
| H7_replication | **SUPPORTED** | both salts repeat every check |
| H8_external_review | **BLOCKED** | external review NOT OBTAINED |

## The finding

**A conflict audit is only as independent as its auditor.** A biased auditor turns a visible conflict
into a confident wrong resolution (3/3 wrong). A 2-of-3 audit majority with two truthful auditors
absorbs the bias (3/3 correct); a captured 3-of-3 majority inverts it (3/3 wrong). The memory shows the
conflict either way; it never authorizes.

## What this does not show

Constructed facts and claims on one host; the truth audit is a reference, not a deployment oracle; the
bias is a shared value on the contested facts; no external reviewer; 0 model calls; engine source
withheld; external reviewer **NOT OBTAINED**.
