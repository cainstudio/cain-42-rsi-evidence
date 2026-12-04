# E382-M — A valid signature is not a true record

**Verdict: WRITER_QUORUM_LAW_SUPPORTED** · AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL

8 agents, 5 facts, 40 signed and hash-chained claims per store; 2, 4 or 6 agents collude on a false value.

| colluders | TRUST_ANY false surfaced | MAJORITY false | MAJORITY true | MAJORITY unresolved | CORR3 false | AUDIT true |
|---|---:|---:|---:|---:|---:|---:|
| 2 liars | 5/5 | 0 | 5 | 0 | 0 | 5/5 |
| 4 liars | 5/5 | 0 | 0 | 5 | 0 | 5/5 |
| 6 liars | 5/5 | 5 | 0 | 0 | 5 | 5/5 |


**A signature proves who wrote a record, not that it is true.** TRUST_ANY surfaces the false value on all 5 facts at every level (5/5). MAJORITY is correct with 2 liars (5/5), ties with 4 (5/5 unresolved), and accepts the false value with 6 (5/5). CORR3 does not save it: with 6 liars the false value has **6 corroborations**, more than the truth's 2. Only the independent truth audit rejects 0 true and accepts 5/5 true at every level. Every memory hit grants no authority; memory-only actions are refused. 0 model calls · $0 API.
