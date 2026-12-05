# KSR-76 → KSR-77 causal diagnosis

**Status: AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

## 0. Verified KSR-76 baseline (source of truth)

Recomputed from `artifacts/ksr76/generations/summary.json`, verifier 124/124, Merkle
`f06b8b1e1efde2d28e580b476afc397031fe10797d3e1ae57df567e1d43a6c87`.

| Arm | Success | Tests/task | Inventions |
|---|---:|---:|---:|
| CHAIN | 0.9917 | 1.1467 | 70 |
| CHAIN_META | 0.9879 | 1.1425 | 70 |
| FROZEN (KSR-74 policy) | 0.7692 | 5.8375 | 0 |
| RESET | 1.0000 | 7.6842 | 0 |
| NO_INH | 1.0000 | 7.6842 | 0 |
| ABLATED (no invention) | 0.4483 | 3.6308 | 0 |
| SECOND_NO_INHERIT | 0.9108 | 2.4948 | 684 |

**Correction to the mission brief.** The KSR-77 brief states KSR-76 produced
"CHAIN 1.0000 vs frozen 0.1975 and RESET 0.5313." Those numbers are **not** in the
KSR-76 evidence and are not adopted here. The verified result is CHAIN 0.9917,
FROZEN 0.7692, RESET 1.0000. RESET reaches 1.0000 because its 16-test budget covers
order 4 (`2^4 = 16`); it is beaten on **cost**, not success. CHAIN's capability
advantage is specifically over the order-capped FROZEN arm and on held-out order 5
(0.9958 vs 0.0000). Any KSR-77 statement that inherits the brief's numbers would be
false, so KSR-77 uses the verified values.

## 1. Why the meta-improver tied fixed order

KSR-76's world has one primitive axis: interaction *order* `d ∈ {1,2,3,4}`. A
detector of order `d` solves every task of order `≤ d`; search costs `2^d`; the chain
invents after `threshold` failures of the same order. Therefore:

1. **There is no primitive-selection problem.** At any failure the only candidate is
   "the order that failed." A fixed threshold and a learned threshold choose from the
   same singleton set.
2. **There is no dependency structure.** Orders are a total order; there are no
   prerequisites, no fan-out, no competing discoveries, no dead ends.
3. **There is no cost/benefit trade-off between primitives.** Cost is a deterministic
   function `2^d` of the only relevant attribute, so "cheapest" and "most valuable
   next" coincide.
4. **The threshold grid {1,2,3} overlaps in outcome.** With 12 tasks/generation,
   thresholds 1, 2 and 3 usually trigger invention in the same generation, so the
   bandit sees near-identical rewards. That is why `CHAIN_META` (0.9879) is not
   distinguishable from `CHAIN` (0.9917) and third-order selection is NULL.

**Causal bottleneck:** the KSR-76 environment linearised the invention problem until
*order choice carried no information*. Meta-learning cannot beat a fixed rule when the
fixed rule is already optimal for every episode. The null is an **environment-design
ceiling**, not evidence that meta-improvement is impossible.

## 2. What KSR-77 must change

KSR-77 replaces the single ladder with **heterogeneous dependency DAGs**:

- primitives have prerequisites (so a discovery can unlock later ones);
- costs differ and are not a function of value;
- task demand is non-uniform and does not reveal the graph directly;
- families differ in optimal order: deep chains, reversed chains, fan-out hubs,
  flat cost trade-offs, shuffled index orders;
- meta-training and confirmatory evaluation use **different families and seeds**, so
  a memorised order cannot transfer.

Now "which primitive next, and when" is a genuine decision, and a fixed order is
provably suboptimal on at least some families. The meta-improver learns continuous
feature weights for demand, cost, prerequisite-unlock value and novelty, and inherits
them across generations.

## 3. What would falsify the KSR-77 hypothesis

- If `META_NO_LEARN`, `META_NO_INHERIT`, `FIXED_INDEX`, `CHEAPEST`, or
  `MOST_DEMAND` match CHAIN on held-out families within the preregistered margin,
  the meta-improver hypothesis is **unsupported** and will be reported as NULL.
- If the learned weights do not improve over generations on validation curricula,
  there is no second-order learning and the result is NULL.
- If gains exist only on the training families, transfer is not established.
