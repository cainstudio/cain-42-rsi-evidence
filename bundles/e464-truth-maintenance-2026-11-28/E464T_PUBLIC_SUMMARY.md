# E464-T — Truth maintenance under retraction: a support set is a claim, not a proof

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: `TRUTH_MAINTENANCE_VERIFICATION_SUPPORTED`.** Six of six run hypotheses held.

Twelve base facts; twenty derived facts from **opaque** rules; every derived fact signed into one
governed memory with the **support set** its agent reported. Then one base fact is **retracted**.

| forty worlds, twenty queries each | salt 1 | salt 2 |
|---|---|---|
| untracked (`stale`): stale answers | 6.45 | 6.17 |
| dependency graph (`deps`): stale / refused | **0.00** / 6.45 | **0.00** / 6.17 |
| invalidate **and verify** (`deps_verified`): correct / derivations | **20/20** / 6.45 | **20/20** / 6.17 |
| full recomputation: correct / derivations | 20/20 / 20.00 | 20/20 / 20.00 |

**Verification is cheaper than recomputation.** With honest records the dependency graph refuses the
affected facts and never answers stale; re-executing just those facts answers all twenty correctly at
**32% / 31%**
of the derivations a full recomputation needs.

**One forged support defeats both cheap policies.** An agent omits the retracted fact from its support
set. Now `deps` and `deps_verified` each answer **1** stale query on **every** world, while a full
recomputation answers **0**. A four-fact audit still answers stale in **22**
and **27** of 40 worlds; eight facts in 10 and
17. **A sampled audit is not a guarantee.**

**The law:** an invalidated dependency graph is a claim about *why* a fact is true. Re-execution is
what turns that claim into evidence — and the only policy that is stale-free under a forged support is
the one that re-derives what it answers.

**321** signed memory entries per salt; chain and every signature
verify; duplicate write refused; foreign tenant sees nothing; memory cannot authorize; tampering is
detected; **4 distinct OS processes** on one chain; **0 model calls**, $0 API.
