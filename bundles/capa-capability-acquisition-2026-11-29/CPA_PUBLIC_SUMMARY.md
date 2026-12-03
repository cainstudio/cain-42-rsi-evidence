# CPA — acquire a capability, then test whether it travels

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: `CAPABILITY_ACQUISITION_AND_COMPOSITION_SUPPORTED`.** A DPLL prover with a fixed weak branching rule is given a
development set it can only partly solve. The organism searches a declared rule grammar at an
**equal literal-visit budget**, admits a rule only if it is sound and useful **and** a second OS
process reproduces it exactly, then runs sealed arms on fresh instances of the same family and on an
unseen family (4-SAT).

| salt | BASE | BRANCH | POL | COMPOSED | WRONG | ORACLE | unseen BASE | unseen BRANCH |
|---|---|---|---|---|---|---|---|---|
| salt1 | 11/24 | 24/24 | 13/24 | 24/24 | 13/24 | 24/24 | 9/24 | 21/24 |
| salt2 | 13/24 | 23/24 | 13/24 | 23/24 | 10/24 | 24/24 | 10/24 | 18/24 |

**Capability gap (sealed, in-family):** 13 / 10 more instances solved by the acquired rule than by the incumbent, at the same work.
Pooled exact McNemar **b=23 c=0, p=2.38419e-07**.

- **Acquired:** `occ_balance/positive/plain` (branching) and `first/occ/plain` (polarity) on salt 1; `min_neg/positive/plain` and `first/occ/plain` on salt 2.
- **Refused:** the probing offer was refused on both salts — `NO_UTILITY_AT_EQUAL_WORK` / `NO_UTILITY_AT_EQUAL_WORK`. It buys fewer decisions with more inference work and loses at equal literal visits.
- **Composition:** COMPOSED 24/24 / 23/24 against BRANCH 24/24 / 23/24 — supported.
- **Transfer:** on the unseen family BRANCH 21/24 / 18/24 against BASE 9/24 / 10/24 — supported.
- **Retention:** the stored capability replays exactly after the registry grows (True / True).
- **Exploratory (post-hoc, never gated):** {"salt2": {"offered_polarity_alone": 11, "offered_composition": 23, "branch_alone": 23, "note": "post-hoc, exploratory, never gated: the polarity offer failed the dev gate; this asks whether composing it with the admitted order would have added anything on the sealed set"}}.

**0 model calls**, $0 API. Every governed memory chain and signature verifies; replay refused;
tampering detected; memory cannot authorise.

## The law

**A capability is a rule plus the evidence that admitted it.** The gap here was not in the prover's
logic but in its *order*: at the same literal work, a different branching rule solves
13 / 10 more sealed instances. The same experiment refuses a
plausible-looking capability (probing) because it does not pay at equal work, and it keeps the
acquired rule usable after the registry changes. Composition did not add capability beyond the
branching rule; it was safe, not additive.

## Limits

- Constructed random CNF families; verdicts are objectively checkable but this is not an external SAT benchmark.
- The rule grammar is human-designed; the organism selects and verifies a rule, it does not invent a new inference rule.
- The 'unseen' family (4-SAT) is a near transfer (still random CNF at a different width and density); far/structural transfer is not attempted.
- The incumbent is one fixed weak rule; a stronger incumbent would shrink the measured gap.
- UNSAT is established by exhaustive DPLL completion, not by a third-party DRAT proof object.
- The independent re-execution is a second OS process on the same host, not an independent organisation.
- Two salts x 24 instances; the examiner is a program; 0 model calls; external reviewer NOT OBTAINED; not general RSI.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
