# EBL — the experiment budget ledger: lend it, don't waste it

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: `EXPERIMENT_BUDGET_LEDGER_SUPPORTED`.** Each agent holds a bounded endowment of experiments.
An agent that finishes its easy family early has surplus; an agent facing a hard family is starving.
The colony may move the surplus through a signed, nonce-bound, solvency-checked ledger.

| solved (of 480 task slots) | salt 1 | salt 2 | attempts (s1) | unused units (s1) |
|---|---|---|---|---|
| POOL (central allocator, upper bound) | 313.5 | 314.25 | 376.0 | 16.0 |
| **LEDGER (signed, solvency-checked)** | **313.5** | **314.25** | **376.0** | **16.0** |
| AUDIT (caps an inflated advertisement) | 313.5 | 314.25 | 376.0 | 16.0 |
| HALF (only half the surplus moves) | 301.3333 | 301.5833 | 360.0 | 80.0 |
| STATIC (no transfers) | 282.75 | 283.75 | 336.0 | 176.0 |
| TRUST (takes the advertisement at face value) | 332.5833 | 331.75 | 400.0 | -80.0 |

- **The ledger matches the central allocator exactly** (313.5 = 313.5 and 314.25 = 314.25)
  with **no central planner**, and beats wasting the surplus by **+30.75 / +30.5** tasks.
- **More lending is better**: full surplus beats half by **+12.17 / +12.67**.
- **Trust looks best and is not**: TRUST reports the highest raw score (332.5833 / 331.75) but
  overdraws the lender and funds **24.0 / 24.0** unbacked attempts per world; its
  **backed** capability is 313.4167 / 314.25, i.e. the same as the ledger.
  A signature proves authorship, not solvency.
- **Governance:** every memory verifies its chain and signatures; replay refused; tamper detected;
  **no authority from memory**.

**0 model calls**, $0 API, two committed salts, six arms, twelve worlds per salt.

## The law

**A transfer is a grant of budget, and a signature proves authorship, not solvency.** Lending surplus
through a nonce-bound, sum-conserving ledger reaches the central optimum without a central planner.
Accepting an advertisement at face value produces a better-looking number and no more real capability.
