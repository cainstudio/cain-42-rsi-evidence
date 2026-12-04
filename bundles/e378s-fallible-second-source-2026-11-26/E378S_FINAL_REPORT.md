# E378-S — final report

**NOT_SUPPORTED_TIE_ESCALATION** · AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL

Generated 2026-11-26T17:14:48Z at `d32a80e9f4039cce953cc2915780baebf823224c`. 48 episodes.

## The rule

A second source is not a clean reference by assumption. A source tie is information: escalate it to a third source. A clean third source repairs both a source-specific fault and a noisy second source; a fallible third source is a bounded improvement, not a guarantee.

## Exact/24 primary

| policy | B=0% | B=1% | B=5% |
|---|---|---|---|
| SINGLE_A | 15 | 15 | 15 |
| B_ONLY | 24 | 23 | 13 |
| DUAL_NOCHANGE | 24 | 24 | 23 |
| DUAL_ESCALATE_CLEAN | 24 | 24 | 23 |
| DUAL_ESCALATE_FALL | 24 | 24 | 23 |

## Hypotheses

| hypothesis | verdict | detail |
|---|---|---|
| H1_clean_second_source | SUPPORTED | with a clean second source DUAL_NOCHANGE is exact with 0 false revocations |
| H2_fallible_second_source | SUPPORTED | at 5% second-source noise DUAL_NOCHANGE ends exact 23/24 or has false revocations |
| H3_tie_escalation_clean | NOT_SUPPORTED | escalating a tie to a clean third source is exact with 0 false revocations at every second-source rate |
| H4_escalation_cost | SUPPORTED | escalation costs at most 1.5x the no-change labels |
| H5_fallible_escalation | SUPPORTED | a 1% fallible third source is never worse than no-change |
| H6_replication | NOT_SUPPORTED | replication exact: {'SINGLE_A': {'0.0': 16, '0.01': 16, '0.05': 16}, 'B_ONLY': {'0.0': 24, '0.01': 24, '0.05': 11}, 'DUAL_NOCHANGE': {'0.0': 24, '0.01': 24, '0.05': 24}, 'DUAL_ESCALATE_CLEAN': {'0.0': 24, '0.01': 24, '0.05': 24}, 'DUAL_ESCALATE_FALL': {'0.0': 24, '0.01': 24, '0.05': 24}} |
| H7_external_review | BLOCKED | no external reviewer; no third-party audit |

## Limits

- constructed exact-length DNF worlds; one-row drifts only
- A has a 1% shared fault; B has independent per-read noise at 0/1/5%; C is clean or 1%
- a tie is escalated only in the two escalation arms
- the union lease is a fixed public order
- labels are a design cost, not money or latency; one host; 0 model calls; $0 API
- engine source withheld; the standalone verifier recomputes the arithmetic and hypotheses
- external reviewer NOT OBTAINED; no third-party audit; not general intelligence
