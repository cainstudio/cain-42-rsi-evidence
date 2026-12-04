# E392-A — Audit the contested facts, not a random sample

**Verdict: DISAGREEMENT_AUDIT_SUPPORTED** · AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL

8 writers, 20 facts; 5 agents lie on facts 0–4 (truth 3 vs false 5, margin 2); 15 facts are unanimous truth (margin 8). Same 5-fact audit budget:

| policy | audits | false facts certified | true facts certified | unresolved |
|---|---:|---:|---:|---:|
| NONE | 0 | **5/5** | 15 | 0 |
| RANDOM_5 | 5 | **2/5** | 13 | 0 |
| **DISAGREE_5** | **5** | **0/5** | **15** | 0 |
| AUDIT_ALL | 20 | 0/5 | 0 | 0 |

**A random sample certifies only the facts it touches; a disagreement-first audit touches the facts whose majority is cheapest to flip.** At the same 5 audits, disagreement leaves 0 false facts and random leaves 2. Full audit is exact. 0 model calls · $0 API.
