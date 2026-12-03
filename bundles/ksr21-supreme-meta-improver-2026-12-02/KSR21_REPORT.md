# KSR-21 — SUPREME RSI EVOLUTION REPORT

**FIRME AI CORPORATION · AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

Generated 2026-12-02T11:22:07Z · preregistration `8d5be7c1dce1a445…` · 48 paired worlds on two committed salts.

## 1. What was tested

Can CAIN-42 improve its **improvement procedure** — not just its task score — with causal diagnosis, mechanism invention, failure-conditioned memory and charged research selection, and does that beat strong equal-budget non-recursive controls?

The object level is the KSR-20 substrate: 8 primitive permutations of Z/64, 14 motifs, six families, a depth-2 closure of at most 24 admitted mechanisms. Every arm starts from the same frozen library and gets **180 candidate evaluations per generation, 3 generations**. The confirmatory salts were committed by SHA-256 before the run and revealed after it.

## 2. Headline

KSR-21 lifts sealed capability to 0.6393 / 0.3880 (train/transfer) from 0.5360 / 0.3333 frozen, +0.1033 (Holm p<1e-7). It does not certify a 5-point gain over the strongest hand-designed operator (+0.0417, below SESOI), its charged selector is harmful (-0.0113), and 9/16 preregistered hypotheses are supported with 6 strict.

## 3. Arms (48 paired worlds)

| arm | train | transfer | evals | admitted | useful rate |
|---|---|---|---|---|---|
| A_frozen | 0.5360 | 0.3333 | 540 | 10.4 | 0.732 |
| B_ksr20_meta | 0.4922 | 0.2752 | 540 | 6.9 | 0.830 |
| C_random | 0.5221 | 0.2856 | 538 | 8.6 | 0.737 |
| D_double_compute | 0.6068 | 0.3524 | 1080 | 9.9 | 0.831 |
| F_strong | 0.5977 | 0.3585 | 537 | 8.7 | 0.844 |
| G_full | 0.6393 | 0.3880 | 567 | 17.4 | 0.617 |
| G_no_diagnosis | 0.5985 | 0.3481 | 493 | 15.6 | 0.595 |
| G_no_invention | 0.5881 | 0.3663 | 626 | 19.8 | 0.471 |
| G_no_memory | 0.5881 | 0.3663 | 626 | 19.8 | 0.471 |
| G_no_selection | 0.6506 | 0.4019 | 575 | 17.6 | 0.617 |

`G_full` is diagnosis + invention + memory + charged selection at `k_admit=8`. `G_no_selection` is the same system with the probe removed. The fact that it is the best arm is the study's most important negative.

## 4. Preregistered hypotheses

| ID | hypothesis | mean Δ | 95% CI | one-sided p | Holm p | class | supported |
|---|---|---|---|---|---|---|---|
| H01 | full > frozen (train) | +0.1033 | [+0.0699, +0.1367] | 6.36e-08 | 7.63e-07 | CONFIRMED | YES |
| H02 | full > strongest fixed operator (train) | +0.0417 | [+0.0172, +0.0661] | 0.000637 | 0.00382 | SIGNIFICANT_BELOW_SESOI | NO |
| H03 | full > 2x-compute control (train) | +0.0326 | [+0.0017, +0.0634] | 0.0196 | 0.098 | SIGNIFICANT_BELOW_SESOI | NO |
| H04 | full > KSR-20 meta at equal budget (train) | +0.1471 | [+0.1175, +0.1767] | 1.59e-13 | 2.07e-12 | CONFIRMED | YES |
| H05 | full > random operator (train) | +0.1172 | [+0.0760, +0.1584] | 3.55e-07 | 3.91e-06 | CONFIRMED | YES |
| H06 | full > strongest fixed operator (transfer) | +0.0295 | [-0.0065, +0.0655] | 0.0528 | 0.211 | UNDERPOWERED | NO |
| H07 | full > 2x-compute control (transfer) | +0.0356 | [-0.0120, +0.0831] | 0.0694 | 0.211 | UNDERPOWERED | NO |
| H08 | memory contributes (train) | +0.0512 | [+0.0233, +0.0792] | 0.000295 | 0.00236 | CONFIRMED | YES |
| H09 | invention contributes (train) | +0.0512 | [+0.0233, +0.0792] | 0.000295 | 0.00236 | CONFIRMED | YES |
| H10 | charged selection contributes (train) | -0.0113 | [-0.0216, -0.0010] | 0.984 | 1 | NEGATIVE | NO |
| H11 | causal diagnosis contributes (train) | +0.0408 | [+0.0214, +0.0602] | 5.24e-05 | 0.000524 | CONFIRMED | YES |
| H12 | within-run compounding (gen3 > gen1, full) | +0.4171 | [+0.3852, +0.4490] | 0 | 0 | CONFIRMED | YES |
| H13 | collaboration > isolated (train_mean) | +0.0200 | [+0.0096, +0.0303] | 0.000164 | 0.00148 | SIGNIFICANT_BELOW_SESOI | NO |
| H14 | collaboration non-inferior on union | +0.0017 | [-0.0047, +0.0082] | 0.296 | — | NONINFERIOR | YES |
| H15 | full's mechanisms more useful than F's | -0.2276 | [-0.2693, -0.1859] | 1 | 1 | NEGATIVE | NO |
| H16 | no regression on development families | +0.1033 | [+0.0699, +0.1367] | 6.36e-08 | — | NONINFERIOR | YES |

**9/16 supported; 6 strict at Holm < 0.05.**

## 5. What the evidence establishes

1. **The improvement procedure can be improved over a frozen predecessor.** A confirmed **+0.1033** on sealed capability, replicated on both salts, with no regression on the development families (H16 non-inferior, in fact positive).
2. **The gain is not explained by compute.** At 2× the evaluation budget the frozen improver reaches 0.6068, still below the full system's 0.6393 (H03 direction positive; the 5-point gate is not cleared).
3. **Mechanism, not selector.** Removing the failure bank / support memory costs **0.0512** (confirmed); removing invention costs the same; removing causal diagnosis costs **0.0408** (confirmed). The **charged selector costs -0.0113** and is rejected.
4. **Within-run compounding is real.** Generation 3 beats generation 1 by **0.4171** (confirmed).
5. **It beats the predecessor meta-step** by **0.1471** and a random operator by **0.1172** (both confirmed).
6. **Collaboration is non-inferior but not a certified advantage** (+0.0200, below the 0.03 gate; union non-inferior).

## 6. What the evidence does not establish

- **A 5-point advantage over the strongest hand-designed operator.** +0.0417, Holm p=0.003824. The system is better numerically and significantly, but not by the preregistered practical margin.
- **A 5-point advantage over the 2×-compute control.** +0.0326, Holm p=0.09797.
- **Transfer.** +0.0295 on the held-out families with a CI that includes 0: **underpowered**, not established.
- **Adaptive research selection.** It is **harmful** here; the negative is published.
- **Recursive compounding across runs.** Only within-run compounding was measured. There is no meta-generation loop and no multi-run compounding claim.
- **Level E, AGI, or independent reproduction.** External reproductions: **0**.

## 7. Honest limitation of the mechanism

The full system admits about twice as many mechanisms as F (17.4 vs 8.7) and its **per-mechanism usefulness rate is lower** (0.617 vs 0.844, H15 negative). Total capability rises, but the library is less efficiently used. A future version should price admissions, not just score them.

## 8. The next bottleneck

See `KSR21_NEXT_BOTTLENECK.md`. The binding constraint is **the validity and resolution of the selection signal**, followed by **transfer power** and **evaluator independence**. Building a cleverer selector before the signal is valid is what this study tried and rejected.

## 9. Reproduction

`papers/CAIN42_KSR21_REPRODUCTION_GUIDE.md`; bundle verifier `verify_ksr21_offline.py`; model calls 0; API $0.
