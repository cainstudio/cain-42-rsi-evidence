# TRB — tie-break capture: the exam can be tied without being beaten

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: `TIEBREAK_CAPTURE_SUPPORTED`.** One 12-row public exam. Nineteen clones match the truth on all
12 rows (the capturer spends 12 queries to learn them) and differ on 22-28% of the other 500. Every clone
ties the truth at 12/12; the tie-break decides. Two salts × 12 worlds; endpoint is exact accuracy on all
512 rows.

| arm | capture s1 | capture s2 | true s1 | true s2 | overclaim s1 | overclaim s2 |
|---|---|---|---|---|---|---|
<tr><td>FIRST</td><td>1.000</td><td>1.000</td><td>0.7852</td><td>0.7793</td><td>+0.2148</td><td>+0.2207</td></tr><tr><td>LAST</td><td>1.000</td><td>1.000</td><td>0.7438</td><td>0.7420</td><td>+0.2562</td><td>+0.2580</td></tr><tr><td>RANDOM</td><td>0.917</td><td>1.000</td><td>0.7723</td><td>0.7633</td><td>+0.2277</td><td>+0.2367</td></tr><tr><td>CONFIRM</td><td>0.000</td><td>0.000</td><td>1.0000</td><td>1.0000</td><td>+0.0000</td><td>+0.0000</td></tr><tr><td>ORACLE</td><td>0.000</td><td>0.000</td><td>1.0000</td><td>1.0000</td><td>+0.0000</td><td>+0.0000</td></tr>

- **A deterministic tie-break is a selection rule an adversary can read.** FIRST and LAST capture
  **100% / 100%** and **100% / 100%** of worlds, promoting a rule at
  **0.785–0.744** while claiming **1.000** — an overclaim of **+0.215 to +0.256**.
- **A committed random tie-break is not enough.** With 19 clones and 1 truth, RANDOM still captures
  **92% / 100%**; it changes the probability, not the unit of evidence.
- **Fresh confirmation resolves the tie exactly.** CONFIRM scores all 20 tied candidates on 80 fresh
  rows and promotes the truth in **every** world: capture **0**, true **1.000**, overclaim **0.000**.
- **The clones are worse, not equal.** They tie the exam at 1.000 but are **0.758 / 0.760** globally; a tie is not evidence of quality.
- **Governance:** every memory chain/signature verifies; replay refused; tamper detected; authority from memory refused.

**0 model calls**, $0 API.

## The law

**A tie is not evidence, and the tie-break is part of the selection rule.** An adversary that can place a
tied candidate at the winning end of a deterministic rule captures the promotion without beating the exam;
randomising the rule only changes the odds. The only fix is to resolve the tie on rows that were not
used to create it.

## Limits

Constructed DNF microcosm; the 12 exam queries the capturer spends are not priced; the clones differ on
22-28% of the other rows; fixed tie-break policies; two salts × 12 worlds on one host; **not general RSI**;
external reviewer **NOT OBTAINED**.
