# E368-B Next Plan

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

The barrier and the commit lock are in-process. The next step is a **shared batch queue and a
distributed commit lock**: two issuer processes on one host (or two hosts) submit to one batch,
one process anchors, and the chain is ordered by a database transaction rather than a process lock.
After that: a receipt store for batch roots (so an auditor can fetch proofs by batch), anchor
failover across clusters, and an external reviewer. **External reviewer: NOT OBTAINED.**
