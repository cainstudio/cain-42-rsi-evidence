# MEC-1 — the ceiling is not one operator's fault

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL** · **Verdict: `NOT_SUPPORTED`** · external review NOT OBTAINED · 0 model calls

| salt | FLAT | BACKFIT | SEARCH | SEARCH_ONLY | BLOAT | ORACLE |
|---|---|---|---|---|---|---|
<tr><td>d377d4e1</td><td>0.7221</td><td>0.8133</td><td>0.8356</td><td>0.7596</td><td>0.7240</td><td>0.8869</td></tr><tr><td>eaa58f0e</td><td>0.7477</td><td>0.8275</td><td>0.8408</td><td>0.7858</td><td>0.7513</td><td>0.8883</td></tr>

## Hypotheses
- **H1_beats_flat**: False
- **H2_beats_backfit**: False
- **H3_recovers_structure**: False
- **H4_shallow_no_harm**: True
- **H5_deterministic**: True
- **H6_two_group_near_perfect**: False
- **H7_three_group_ceiling**: True
- **H8_external_review**: BLOCKED

## What the experiment found
1. **Structural search helps, but below the gate.** SEARCH reaches 0.8356 / 0.8408
   against FLAT 0.7221 / 0.7477: **+0.1135 /
   +0.0931**. H1 misses the 0.10 gate on one salt.
2. **Backfitting was stronger than the theory predicted.** BACKFIT scores 0.8133 /
   0.8275; the prior claim that residual backfitting is blind to XOR marginals is **not
   supported in practice**, because the base depth-2 tree already captures part of the interaction.
3. **Three-group structure is where the operator matters.** SEARCH lifts three-group accuracy to
   0.7842 / 0.8275
   against FLAT 0.6279 / 0.7696.
4. **About five points of headroom remain.** ORACLE is 0.8869 / 0.8883;
   the remaining gap is split between the operator grammar and the 40-label pick.

## Limits
Constructed microcosm; operator-designed grammar; 40-label selection; two salts on one host; engine
withheld. See `MEC1_LIMITATIONS.md`.