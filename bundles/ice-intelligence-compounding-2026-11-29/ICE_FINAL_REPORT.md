# ICE — Intelligence Compounding Engine

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict: first-order acquisition SUPPORTED; compounding L1/L2/L3 NOT_SUPPORTED; retention PASS.**

## What was asked

Can a persistent organism acquire a rule capability on one CNF family, transfer and retain it, learn a
better research allocation from its own signed outcomes, and improve again on a third family at matched
budgets on sealed tasks?

## Sealed result (16 sealed instances per family per salt)

**Generation 1 — random 3-SAT**

| salt | FROZEN | NO_MEMORY | TRANSFER | M0 | M1 | M2 | ORACLE |
|---|---|---|---|---|---|---|---|
| salt1 | 8 | 16 | 8 | 16 | 16 | 16 | 16 |
| salt2 | 10 | 16 | 10 | 16 | 16 | 16 | 16 |

The acquired rule lifts the frozen baseline from **8/16 and 10/16 to 16/16** on both salts (+8/+6).
This is the first-order result: a real capability was discovered, verified at equal work and retained.

**Generation 2 — random 4-SAT (near transfer)**

| salt | FROZEN | NO_MEMORY | TRANSFER | M0 | M1 | M2 | ORACLE |
|---|---|---|---|---|---|---|---|
| salt1 | 11 | 11 | 11 | 14 | 14 | 14 | 14 |
| salt2 | 9 | 14 | 9 | 12 | 12 | 12 | 14 |

Transferred capability is **unstable**: +3 on salt 1, -2 on salt 2 against a no-memory colony that
researches the new family from the incumbent. Pooled M0 26 vs NO_MEMORY 25, exact McNemar p = 1.0.

**Generation 3 — graph 3-colouring (far transfer)**

| salt | FROZEN | NO_MEMORY | TRANSFER | M0 | M1 | M2 | ORACLE |
|---|---|---|---|---|---|---|---|
| salt1 | 15 | 15 | 15 | 16 | 16 | 16 | 16 |
| salt2 | 16 | 16 | 16 | 16 | 16 | 16 | 16 |

Every arm is at the ceiling (15-16/16): this family cannot discriminate transfer.

## Hypotheses

| Hypothesis | Verdict | Why |
|---|---|---|
| L1 compounding (M0 > NO_MEMORY on G2+G3) | **NOT_SUPPORTED** | G2 +1/-2; G3 at ceiling; pooled p=1.0 |
| L2 learned research policy (M1 > M0 on G2) | **NOT_SUPPORTED** | allocation changed to 14/1/1; same winner |
| L3 meta-policy (M2 > M1 on G3, both salts) | **NOT_SUPPORTED** | M2 == M1 on both salts |
| H4 retention | **PASS** | G1 capability recovered after G3: 16 vs 8/10 |

## What this means

1. **Capability acquisition is real.** A governed search at equal literal work found `occ/positive` and
   `occ_balance/positive`, and both generalised to sealed instances of the same family.
2. **Transfer is not free.** A rule that is strong on 3-SAT can constrain the search on 4-SAT: branch
   candidates inherit the transferred polarity, so a bad base narrows the space. Salt 2 lost 2 instances.
3. **A learned allocation is not a better allocation.** The policy learned to spend almost everything on
   branching, and still selected the same rule the fixed 8/5/3 plan selected. Changing the budget split
   did not change the discovery, so Level 2 has no effect to measure.
4. **Level 3 is not established.** With only a two-value capability family and a saturated third family,
   there is no room for a meta-policy to compound.
5. **Retention is real.** The generation-1 capability survived three generations and a process restart.

The honest conclusion is that this architecture is a **capability acquisition and retention engine**, not
yet a compounding intelligence engine. The next experiment must give the meta-level a search space where
allocation changes the winner and a fourth family with real headroom.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL.**