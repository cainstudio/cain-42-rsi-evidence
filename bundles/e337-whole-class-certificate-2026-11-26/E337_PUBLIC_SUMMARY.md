# E337 — Whole-Class Certificates

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL** · **Verdict: WHOLE_CLASS_CERTIFICATE_SUPPORTED**

E333's certificate is canonical; E337 asks what it costs to rule out **every** wrong ≤4-state
language, not just the decoys a learner saw. Across 6 primary worlds
(plus 6 replication worlds):

- A **class certificate of 8.0 rows** covers all
  57,067 wrong languages (0 uncovered worlds); the canonical
  CLOSED set needs 17.333 rows and the observation table
  22.5.
- A certificate fitted to the observed one-edit decoys misses **55,972
  wrong languages** on the primary salt; the class certificate misses none.
- STATE_ONLY is smaller (8.167 rows) but unsound:
  6 primary worlds have wrong languages it cannot refute.
- The exact ILP attempt is reported as descriptive; no optimality claim.

**Practical rule:** certify against the declared class, not against the adversary you tested.
**Limit:** constructed 4-state DFAs; horizon 8; soundness is relative to ≤4-state machines; greedy,
not proven minimum; one host; 0 model calls; external reviewer NOT OBTAINED.
