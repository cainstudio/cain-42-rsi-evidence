# KSR-77 — Evolving the intelligence that chooses what to invent

**Status: AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

## Verdict: PARTIAL

KSR-77 removed the KSR-76 ceiling by replacing a single ordered ladder with
heterogeneous dependency DAGs and a nonstationary regime shift. The result is a
real capability and efficiency gain over frozen and fixed-order controls, and a
strong causal effect of inheritance. But the **meta-learning itself does not
clear the preregistered causal gate**: weight learning over the initial policy
adds only +0.0115 success (95% CI -0.0026 to +0.0256), and the chain does not
beat the best fixed-order control (+0.0294, CI -0.0047 to +0.0635).

### Confirmatory arms (fresh seeds, n = 300 held-out curricula)

| Arm | Success | Research units | Cost / solved task |
|---|---:|---:|---:|
| CHAIN | 0.5806 | 9.743 | 1.282 |
| META_NO_LEARN | 0.5690 | 9.743 | 1.579 |
| META_NO_INHERIT | 0.4810 | 9.837 | 1.656 |
| META_NO_FAILMEM | 0.4693 | 9.827 | 1.371 |
| META_NO_SHIFT | 0.5574 | 9.753 | 1.659 |
| COMPUTE_MATCHED | 0.5569 | 9.767 | 1.406 |
| RESET | 0.5185 | 9.843 | 1.185 |
| FROZEN76 | 0.5019 | 9.783 | 2.591 |
| GREEDY_DC | 0.5336 | 9.767 | 2.109 |
| CHEAPEST | 0.5511 | 9.637 | 1.956 |
| MOST_DEMAND | 0.5675 | 9.663 | 1.680 |
| FIXED_INDEX | 0.1051 | 9.930 | 7.689 |
| SHUFFLED_ORDER | 0.0917 | 9.967 | 7.907 |
| RANDOM_ORDER | 0.3796 | 9.893 | 2.384 |

### Primary hypotheses

| Gate | Result | Effect |
|---|---|---|
| H1 capability vs FROZEN76 | **PASS** | +0.0786 [0.0537, 0.1036] |
| H1 capability vs FIXED_INDEX | **PASS** | +0.4754 [0.4389, 0.5119] |
| H2 efficiency vs FROZEN76 | **PASS** | -1.3089 cost/solved [-1.6482, -0.9696] |
| H3 meta vs META_NO_LEARN | **FAIL** | +0.0115 [-0.0026, 0.0256] |
| H3 meta vs META_NO_INHERIT | **PASS (component)** | +0.0996 [0.0673, 0.1318] |
| H4 transfer vs best fixed-order (CHEAPEST) | **FAIL** | +0.0294 [-0.0047, 0.0635] |
| H5 monotonic learning curve | **FAIL** | +0.0008/gen [-0.0006, +0.0022] |
| H6 post-shift adaptation | **PASS** | +0.0621 (gens 11-13 -> 18-20) |
| **Primary pass** | **FAIL** | one or more gates failed |

### What is established

1. **Object-level capability**: CHAIN 0.5806 vs FROZEN76 0.5019 (+0.0786) and
   FIXED_INDEX 0.1051 (+0.4754) on held-out reversed/mixed dependency graphs.
2. **Research efficiency**: 1.282 vs 2.591 cost per solved task versus frozen
   (-1.31).
3. **Inheritance is causal**: removing cross-generation inheritance drops success
   by 0.0996 (CI [0.0673, 0.1318]).
4. **Post-shift adaptation**: validation success rises from 0.560 (gens 11-13) to
   0.622 (gens 18-20).
5. **Control validity**: no pair of arms produces identical invention sets
   (0 duplicate pairs).

### What is NOT established

1. **Second-order learning**: the learned weights add only +0.0115 over the
   fixed initial policy, not significant. The architecture and inheritance carry
   the gain, not the learning.
2. **Transfer over the best fixed-order control**: the chain is +0.0294, just
   under the SESOI of 0.03, with a CI that crosses zero.
3. **Oracle superiority**: CHAIN 0.5806 vs the true-demand oracle 0.5675, a
   statistical tie (+0.0131, CI [-0.0213, 0.0474]).
4. **Monotonic compounding**: the 20-generation curve is essentially flat.
5. **Third-order intelligence**: NULL.
6. **Multilineage complementarity**: NOT_TESTED (deferred per Phase 9).
7. **External reproduction**: 0.

### The measured bottleneck

The exploratory headroom diagnostic (separate seeds) estimates a policy-class
ceiling of **0.6359** against a demand-oracle level of
**0.5693**, i.e. about **+0.0667**
of available headroom over the oracle. The frozen learner captured only +0.013.
So the null is attributable to the **meta-optimizer's sample efficiency and
cross-family transfer**, not to a hard environment ceiling. This is the concrete
target for KSR-78.

### Integrity

- Prereg SHA-256: `8869a11de388c63833aa792c5ccf7019ee14a7b131dac44e9ca5945954c806ee`
- Method SHA-256 (frozen): `e8c8baa38b5bf8d56be48cdc558b495e631ce0bd36b2e8440270c65a75d46352`
- KSR-76 baseline Merkle: `f06b8b1e1efde2d28e580b476afc397031fe10797d3e1ae57df567e1d43a6c87`
- Confirmatory rows: 4200 (300 curricula x 14 arms)
- Verify: `python3 artifacts/ksr77/verify_offline.py`
