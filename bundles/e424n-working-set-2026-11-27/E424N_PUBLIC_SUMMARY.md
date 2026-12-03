# E424-N — The working-set bound

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict: `PARTIAL`.** At **equal total content** (256 records; the solo agent holds all of
them, the four agents collectively hold all of them), the governed memory's advantage is the
**retrieval index**, not the number of agents:

- solo, W=8, no index: **0%**
- solo, W=16, index: **100%**
- colony, W=16, index: **100%**
- colony, W=8, no index: **0%**
- colony, index but W=2: **21.9%**
- colony, index + verified negatives, W=2: **100%** at **1.0**
  candidates examined

The colony matches a solo agent with the same index and the same content (H1, H4); four agents
without the index match a solo agent without it (H2). Negative knowledge reduces the working set
from 16 to 1 (H3), but the preregistered 20% ceiling for index-only W=2 was missed at
21.9%, so **H3 is published NOT_SUPPORTED** and the verdict is PARTIAL.
