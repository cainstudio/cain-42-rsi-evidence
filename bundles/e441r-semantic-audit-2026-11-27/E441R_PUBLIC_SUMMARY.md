# E441-R — The audit is a sample

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict: `PARTIAL`.** A hash check cannot see a coherent false table: final affected
**0%**, never detected. A one-entry spot check also misses it on both salts
(exposure **72** / **72**). A full
re-derivation detects it before the first use (**0** exposure) at cost
**69**. Auditing only the entries the next decisions use is exact and **38% cheaper**
(**43** vs **69**) — but it is **not half**, because the union of
24 decisions covers most of the library. The cheap decision audit is a myth at this scale.

| strategy | exposed uses | final affected | audit cost |
|---|---|---|---|
| NONE | 72 | 0% | 0 |
| HASH | 72 | 0% | 207 |
| SPOT1 | 72 | 0% | 3 |
| FULL | 0 | 100% | 69 |
| DECISION | 0 | 100% | 43 |

**The rule:** integrity hashing is not semantic verification; a spot check is a sample; a full
re-derivation is exact; and the "decision set" is wide, so auditing it is cheaper but not trivial.
