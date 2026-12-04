# ESR — the escrow lifecycle: rotation is not accumulation, and confirmation is finite

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: `ESCROW_LIFECYCLE_SUPPORTED`.** Forty candidate rules; four agents; one governed memory;
**12 generations**; two committed salts × 12 independent worlds. A promotion is judged on the rule's
**exact accuracy on all 2048 rows**, which no agent ever sees as a label set. Budget: **1,440
row-evaluations per active generation**.

| arm | overclaim g11 s1 | overclaim g11 s2 | true g11 s1 | true g11 s2 |
|---|---|---|---|---|
<tr><td>REUSE</td><td>+0.1076</td><td>+0.1298</td><td>0.7882</td><td>0.7822</td></tr><tr><td>ROTATE</td><td>+0.1255</td><td>+0.1170</td><td>0.7958</td><td>0.7880</td></tr><tr><td>ACCUMULATE</td><td>+0.0276</td><td>+0.0221</td><td>0.8092</td><td>0.8066</td></tr><tr><td>CONFIRM_REUSE</td><td>+0.1276</td><td>+0.1253</td><td>0.7821</td><td>0.7821</td></tr><tr><td>CONFIRM_STOP</td><td>+0.0241</td><td>+0.0395</td><td>0.8020</td><td>0.7897</td></tr><tr><td>ORACLE</td><td>+0.0000</td><td>+0.0000</td><td>0.8210</td><td>0.8194</td></tr>

- **Rotation is not accumulation.** A fresh exam every generation (`ROTATE`) overclaims
  **+0.126 / +0.117** at generation 11 — as biased as reusing one exam
  (`REUSE`, +0.108 / +0.130). Fresh rows alone do not fix selection.
- **Accumulation does.** Keeping the evidence and promoting the running mean falls from
  +0.108 at generation 0 to **+0.028 / +0.022** at generation 11, and its rule reaches
  **0.809 / 0.807** against an oracle **0.821 / 0.819**.
- **Fresh confirmation is honest, and finite.** The first eight generations confirm on fresh escrow
  sets and overclaim at most **0.047 / 0.048**.
  But there are only eight sets. After exhaustion, making the used escrow the working exam
  (`CONFIRM_REUSE`) pushes the overclaim to **+0.130 / +0.124**, a jump of
  **+0.098 / +0.089**.
- **Stopping beats reusing.** Carrying the last confirmed rule (`CONFIRM_STOP`) stays honest
  (**+0.024 / +0.039**) and its rule's true accuracy is within **0.02** of the rule
  promoted by reusing the exhausted escrow (0.0198 / 0.0076 apart).
- **Governance:** every memory chain and signature verifies; replay refused; tamper detected;
  authority from memory refused; the escrow is disjoint from selection and the reuse probe is exact.

**0 model calls**, $0 API, two committed salts.

## The law

**Freshness alone is not honesty; accumulated evidence or fresh confirmation is.** An exam is a
finite resource. Once its rows have been seen, promoting on them again is selection, not
confirmation — the winner's curse returns. Either keep accumulating on new rows, or confirm on
unseen rows, or stop claiming.

## Limits

Constructed DNF microcosm; query access is simulated; one fixed 30/3/80 confirmation schedule;
eight escrow sets; two salts × 12 worlds on one host; **not general RSI**; external reviewer
**NOT OBTAINED**.
