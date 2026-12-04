# E382-M — final report

**WRITER_QUORUM_LAW_SUPPORTED** · AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL

Generated 2026-11-26T18:25:25Z at `83fe694b91105928f2ee2bbf0555cde3694b0db7`.

## The law

A signature proves who wrote a record. A count of writers is a quorum, not truth: at n writers with m liars, a majority resolves truth only while honest writers are a majority. Corroboration inherits the same bound. Only a check outside the writer set certifies truth.

| colluders | TRUST false | MAJ false | MAJ true | MAJ unresolved | CORR3 false | AUDIT true |
|---|---|---|---|---|---|---|
| 2 | 5 | 0 | 5 | 0 | 0 | 5 |
| 4 | 5 | 0 | 0 | 5 | 0 | 5 |
| 6 | 5 | 5 | 0 | 0 | 5 | 5 |

## Hypotheses

| hypothesis | verdict | detail |
|---|---|---|
| H1_identity_verified | SUPPORTED | all 40 records per store are signed by a registered key and chain-valid |
| H2_signature_is_not_truth | SUPPORTED | TRUST_ANY surfaces the false value for all 5 facts at every collusion level |
| H3_writer_quorum | SUPPORTED | MAJORITY: 2 liars correct 5/5; 4 liars tie on 5/5; 6 liars accept the false value 5/5 |
| H4_corroboration_is_not_truth | SUPPORTED | with 6 liars, the false value has 6 corroborations and CORR3 accepts it on 5/5 facts |
| H5_external_audit | SUPPORTED | the independent truth audit rejects 0 true and accepts 5/5 true at every level |
| H6_no_authority | SUPPORTED | every hit carries grants_authority:false; a memory-only action is refused |
| H7_replication | SUPPORTED | the replication salt repeats every count |
| H8_external_review | BLOCKED | no external reviewer; no third-party audit |

## Limits

- constructed facts and agents; deterministic keys from a study seed, not real identity
- the false value is shared by all colluders; a split lie is not modelled
- the audit is a truthful reference, not a deployment oracle
- the memory store is a signed list, not the E380-M SQLite store (composition is not re-run)
- labels are a design cost, not money or latency; one host; 0 model calls; $0 API
- engine source withheld; the verifier recomputes signatures, chain, counts and hypotheses
- external reviewer NOT OBTAINED; no third-party audit; not general intelligence
