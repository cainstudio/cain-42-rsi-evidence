# E431-T — The retention boundary

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict: `RETENTION_BOUNDARY_SUPPORTED`.**

Development used fields 0-2 only. A retention policy that forgot the unseen field's macros looked safe on development and cost on the sealed set: **13/24** and **14/24** versus **24/24** for keeping everything. Supersession was safe: **24/24**. Blind forgetting cost: field removed **16/14**, half removed **8/9**. **7/7** probes; 50 signed entries.

**The finding: forget what is superseded, not what development happened not to use.** The memory may forget only when non-use is proven over the declared task class.

## Limits
Constructed value-algebra microcosm; deterministic arithmetic, not LLM agents; the development set deliberately omits field 3; 0 model calls; external reviewer NOT OBTAINED; not general RSI.
