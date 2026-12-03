# CBA — confirmation budget allocation: concentrate the rows, or spread the claim

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: `NOT_SUPPORTED`.** Forty candidate rules; four agents; one governed memory;
a fixed **96-row confirmation pool** split across the top k candidates; two committed salts × 12
worlds; **576 row-evaluations per arm per world**; the endpoint is exact accuracy on all 256 rows.

| arm | k | rows/cand | overclaim s1 | overclaim s2 | true s1 | true s2 |
|---|---|---|---|---|---|---|
<tr><td>TOP1</td><td>1</td><td>96</td><td>+0.0042</td><td>+0.0047</td><td>0.7666</td><td>0.7497</td></tr><tr><td>TOP2</td><td>2</td><td>48</td><td>+0.0460</td><td>+0.0680</td><td>0.7891</td><td>0.7705</td></tr><tr><td>TOP3</td><td>3</td><td>32</td><td>+0.0560</td><td>+0.1270</td><td>0.8034</td><td>0.7637</td></tr><tr><td>TOP4</td><td>4</td><td>24</td><td>+0.1423</td><td>+0.1291</td><td>0.7640</td><td>0.7702</td></tr><tr><td>TOP6</td><td>6</td><td>16</td><td>+0.1976</td><td>+0.1370</td><td>0.7555</td><td>0.7796</td></tr><tr><td>TOP8</td><td>8</td><td>12</td><td>+0.2067</td><td>+0.1604</td><td>0.7725</td><td>0.7910</td></tr><tr><td>ORACLE</td><td>0</td><td>0</td><td>+0.0000</td><td>+0.0000</td><td>0.8496</td><td>0.8431</td></tr>

- **The law holds:** spreading the same confirmation budget over eight candidates inflates the claim
  by **+0.207 / +0.160**, against
  **+0.046 / +0.068** for top two — a gap of
  **+0.161 / +0.092** (H1 SUPPORTED).
- **Concentration is honest only at the extreme.** TOP1 overclaims by **+0.004 / +0.005**;
  TOP2, at 48 rows each, already overclaims **+0.046 / +0.068**, above the preregistered 0.04 gate
  (**H2 NOT_SUPPORTED**).
- **Spreading is not free of capability either.** On salt 1 the best of TOP6/TOP8 is within 0.001 of
  the best of TOP2/TOP3, but on salt 2 spreading is **+0.0091** higher
  (**H3 NOT_SUPPORTED**). A larger confirmation set can occasionally recover a candidate that a smaller
  set would have missed.
- **Two or three still beat one on true accuracy** (H4 SUPPORTED): TOP1's rule is **0.767 / 0.750**
  against the best of TOP2/TOP3 at **0.803 / 0.771**.
- **Governance:** every memory chain/signature verifies; replay refused; tamper detected; authority
  from memory refused.

**0 model calls**, $0 API, two committed salts.

## The finding

**A fixed confirmation budget is a trade-off between certifying a candidate and including the right
one.** Spreading it over more candidates makes the claimed score less trustworthy (each gets fewer
rows, and the winner is the maximum of more noisy estimates), but concentrating it on one candidate
can miss a better rule. The sealed run confirms the inflation law; it does **not** confirm that top-2
is already honest, nor that spreading never helps capability. The honest recommendation is conditional:
certify with as many rows as the candidate deserves, and do not spread a fixed pool merely to look
thorough.

## Limits

Constructed DNF microcosm; simulated query access; fixed 12-row selection and 96-row confirmation
pool; six fixed allocations; two salts × 12 worlds on one host; **not general RSI**; external
reviewer **NOT OBTAINED**.
