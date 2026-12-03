# PRC — the experiment contract: sign the analysis before you see the data

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: `EXPERIMENT_CONTRACT_SUPPORTED`.** Before the first experiment, the colony signs sample size,
statistic and threshold into one governed memory. Afterwards, a third party can tell a contract from a
rationalisation.

| arm | false promotions (nulls) s1 | s2 | true retention s1 | s2 |
|---|---|---|---|---|
| ORACLE (true p) | 0.0 | 0.0 | 1.0 | 1.0 |
| **CONTRACT (n=60, 0.6062)** | **0.0** | **0.0** | **0.75** | **0.75** |
| NONE (naive 0.55) | 0.15 | 0.2 | 0.95 | 1.0 |
| SUBSET (fish five subsets) | 0.5 | 0.6 | 1.0 | 1.0 |
| PEEK (stop at first crossing) | 0.55 | 0.5 | 0.95 | 1.0 |

- **A signed contract controls the null error rate** at 0.0 / 0.0 while keeping
  **0.75 / 0.75** of real improvements.
- **Post-hoc liberty inflates it**: the naive bar promotes 0.15 / 0.2 of nulls, subset fishing
  0.5 / 0.6, and peeking 0.55 / 0.5.
- **The detector is exact**: every non-compliant promotion is flagged and no compliant one is, because the
  contract is signed into the memory **before the first result**.
- **Governance:** chain and signatures verify; replay refused; a contract edited after the fact is detected;
  **no authority from memory**.

**0 model calls**, $0 API, two committed salts, 40 campaigns per salt.

## The law

**A test chosen after the data is a claim, not evidence.** A contract fixes n, statistic and threshold in
advance; compliance is then a property a third party can check, not a matter of trust. The price is power:
a calibrated contract keeps fewer true improvements than an uncalibrated bar.
