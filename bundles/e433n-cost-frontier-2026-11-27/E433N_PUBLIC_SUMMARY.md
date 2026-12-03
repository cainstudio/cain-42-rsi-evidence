# E433-N — The cost frontier of Byzantine retrieval

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict: `RETRIEVAL_COST_FRONTIER_SUPPORTED`.** E427-N/E429-N/E431-N each handled one fault class. E433-N maps the
**joint grid** of f index liars × g store liars (16 cells) and finds the cheapest policy that stays exact.

| f | g | cheapest exact |
|---|---|---|
| 0 | 0 | trust1 |
| 0 | 1 | hash3 |
| 0 | 2 | hash3 |
| 0 | 3 | none |
| 1 | 0 | union3 |
| 1 | 1 | union_hash |
| 1 | 2 | union_hash |
| 1 | 3 | none |
| 2 | 0 | union3 |
| 2 | 1 | union_hash |
| 2 | 2 | union_hash |
| 2 | 3 | none |
| 3 | 0 | full_scan |
| 3 | 1 | full_scan |
| 3 | 2 | full_scan |
| 3 | 3 | none |

- (0,0) trust costs **10.09** work.
- (1,1) union+hash costs **38.38** vs **141.38** for a full scan.
- (2,2) union+hash is still **100%**.
- **g=3 is unrecoverable** (no honest payload; every policy **0%**), and
  f=3 with g<3 is recoverable **only** by a full scan.

**The frontier law:** one honest source per axis is both necessary and sufficient. The cheapest exact
policy is trust when nothing is faulty, union when only the index lies, hash when only the store lies,
union+hash when both lie, and a full scan only when there is no honest index. No policy recovers a
payload that nobody serves.
