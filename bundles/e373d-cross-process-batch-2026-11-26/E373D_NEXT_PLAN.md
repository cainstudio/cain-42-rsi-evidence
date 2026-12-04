# E373-D Next Plan

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

Two OS processes on one host share one SQLite file. Next: a **leased queue with crash recovery**
(reclaim a batch whose leader died, after a bounded lease, without double-anchoring), then **two
hosts** over a network store (PostgreSQL advisory lock or etcd lease) and a **receipt store** so an
auditor can fetch a batch proof by sequence. **External reviewer: NOT OBTAINED.**
