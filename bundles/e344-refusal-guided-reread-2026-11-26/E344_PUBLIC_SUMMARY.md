# E344 — Refusal-Guided Re-reading

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL** · **Verdict: NOT_SUPPORTED**

The refusal points at the row to re-read. At **5%** per-read flakiness, re-reading a fresh row from the
counterexample set completed **79.2%** of cells against **54.2%** for reading
every label three times, at **50%** of the reads. At **10%** it was cheap
(**35%** of five reads) but insufficient: **20.8%** vs
**50.0%** for five reads. The row choice is the mechanism: the counterexample reached
**20.8%**, the last row **0.0%**, all rows **0.0%**. Across
**529** certificates, **0** failed a truthful audit.

0 model calls, $0 API, one host. Limits: constructed worlds; independent per-read noise; honest verified
anchor; ten-repair cap; truthful-audit reference endpoint; external reviewer NOT OBTAINED.
