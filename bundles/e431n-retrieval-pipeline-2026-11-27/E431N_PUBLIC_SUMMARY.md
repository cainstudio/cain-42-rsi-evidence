# E431-N — The retrieval trust pipeline

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict: `RETRIEVAL_PIPELINE_COMPOSITION_SUPPORTED`.** E427-N gave completeness (union) and E429-N gave integrity (pinned
hash). E431-N attacks **both axes at once**: an index liar omits the correct id while a store liar
forges its payload — and the honest index and the honest store are **different replicas**.

- trust one index + one store, split attack: **0%**
- union alone: **0%** (a forged store defeats completeness alone)
- hash alone: **0%** (an omitted id never reaches the hash)
- **union + pinned hash: 100% (split) and 100% (same)**
- when every index omits: union+hash **0%**, full scan **100%**

**The law:** you do not need one fully honest replica. You need **one honest source per axis** —
one index for completeness, one store for integrity. With both axes covered, the composition survives
an attack in which no single replica is fully honest. No operator can recreate a payload that no
replica serves; that is the limit.
