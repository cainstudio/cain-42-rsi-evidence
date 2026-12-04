# TSE — test-set escrow: the exam belongs to the colony

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: `TEST_SET_ESCROW_SUPPORTED`.** Forty candidate rules; four agents; one governed memory;
a fixed budget of **960 experiments per arm per world**; two committed salts × 12 independent worlds.
Promotion is judged on the promoted rule's **exact accuracy on all 256 rows**, which no agent ever
sees as a label set.

| arm | true s1 | true s2 | overclaim s1 | overclaim s2 | poor s1 | poor s2 |
|---|---|---|---|---|---|---|
<tr><td>PROPOSER</td><td>0.7100</td><td>0.7552</td><td>+0.2900</td><td>+0.2448</td><td>0.92</td><td>0.83</td></tr><tr><td>RANDOM</td><td>0.7874</td><td>0.7936</td><td>+0.1258</td><td>+0.1474</td><td>0.58</td><td>0.58</td></tr><tr><td>ESCROW</td><td>0.7731</td><td>0.7881</td><td>+0.1783</td><td>+0.1702</td><td>0.83</td><td>0.67</td></tr><tr><td>ESCROW_CONFIRM</td><td>0.8079</td><td>0.8053</td><td>+0.0150</td><td>+0.0115</td><td>0.50</td><td>0.33</td></tr><tr><td>TRUST</td><td>0.6611</td><td>0.6709</td><td>+0.3289</td><td>+0.3191</td><td>1.00</td><td>1.00</td></tr><tr><td>ORACLE</td><td>0.8431</td><td>0.8372</td><td>+0.0000</td><td>+0.0000</td><td>0.00</td><td>0.00</td></tr>

- **A test the author chose is a claim.** The proposer tests inside its own support subcube and sees
  ~0.95; it promotes a rule at **0.710 / 0.755**, overclaiming by
  **+0.290 / +0.245** — worse than an unbiased sample
  (0.787 / 0.794).
- **Unbiased sampling is not enough.** Selecting the maximum of noisy estimates overclaims even when
  the rows are drawn at random: **+0.126 / +0.147**. Sharing the
  same escrow rows removes the sampling noise but not the winner's curse: **+0.178 / +0.170**.
- **A fresh confirmation certifies the score.** All candidates on 12 shared escrow rows, the top 5 on
  **96 fresh escrow rows**, costs the same 960 experiments and brings the overclaim to
  **+0.015 / +0.012**, while recovering
  **0.808 / 0.805** — **95.8% / 96.2%** of the oracle
  (0.843 / 0.837).
- **A signed claim is not evidence.** Trusting the insider's 0.99 claim promotes a rule at
  **0.661 / 0.671**, overclaiming by **+0.329 / +0.319**.
- **Governance:** every memory chain and signature verifies; replay refused; tamper detected; authority
  from memory refused; a substituted escrow row fails the salt-derived commitment.

**0 model calls**, $0 API, two committed salts, 24 worlds, equal budgets.

## The law

**A test the candidate's author chose is a claim; a fresh confirmation the colony owns is evidence.**
Unbiased sampling is necessary but not sufficient: the maximum of noisy estimates is itself biased.
The exam must be escrowed before the candidates are tested, shared by all candidates, and confirmed
on rows that were not used for selection.

## Limits

Constructed DNF microcosm; query access is simulated; the proposer's exam is modelled as sampling in
its own support subcube; one fixed confirmation schedule; two salts × 12 worlds on one host;
**not general RSI**; external reviewer **NOT OBTAINED**.
