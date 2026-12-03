# VBI — verification by value of information

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: `VALUE_OF_INFORMATION_GATE_SUPPORTED`.** Sixty claims with different defect rates, severities and verification costs; one budget of 60 units;
eight worlds per salt. Not every claim deserves a re-run.

| arm | mean loss s1 | s2 | liar claims verified (s1) |
|---|---|---|---|
| ORACLE (verify only real defects that cost less than the loss) | 3.125 | 4.25 | 0 |
| **VOI (p × true severity / cost)** | **67.625** | **49.0** | 0 |
| VOI on **declared** severity | 98.125 | 65.25 | 10.0 |
| SEVERITY (declared) | 108.875 | 109.625 | 10.0 |
| ALWAYS (verify in index order) | 163.75 | 180.125 | 10.0 |
| RANDOM20 | 232.0 | 259.375 | 2.125 |
| NEVER | 313.5 | 295.75 | 0 |

- **The budget should follow expected loss:** VOI is **21.6% / 16.6%** of NEVER's loss and
  **41.3% / 27.2%** of verifying in index order.
- **Declared severity is captured:** ranking on the declared number costs **145.1% / 133.2%** more loss,
  and the liar consumes **10.0/10.0** units of the 60.
- **VOI is the best non-oracle arm** on both salts.
- **Governance:** every claim records declared and true severity; the over-declarations are found; chain and signatures verify;
  a tampered declaration is detected; **no authority from memory**.

**0 model calls**, $0 API, two committed salts.

## The law

**Verification is a budgeted resource, and the budget should follow expected loss.** Verifying everything wastes it on cheap
claims; verifying nothing eats the severe ones; ranking by a claim's own declaration hands the budget to whoever lies loudest.
