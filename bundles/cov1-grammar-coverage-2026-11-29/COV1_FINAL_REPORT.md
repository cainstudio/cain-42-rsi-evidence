# COV-1 — the ceiling was grammar coverage

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL** · **Verdict: `GRAMMAR_COVERAGE_SUPPORTED`** · external review NOT OBTAINED · 0 model calls

| salt | MATCHED | MISMATCH | MISMATCH_ROOT | FLAT | ORACLE_COVERAGE |
|---|---|---|---|---|---|
<tr><td>997ca2d6</td><td>1.0000</td><td>0.5738</td><td>0.7944</td><td>0.7610</td><td>1.0000</td></tr><tr><td>4a22d266</td><td>1.0000</td><td>0.5648</td><td>0.8125</td><td>0.7258</td><td>1.0000</td></tr>

## Hypotheses
- **C1_matched_removes_ceiling**: True
- **C2_matched_beats_mismatch**: True
- **C3_mismatch_stays_bounded**: True
- **C4_matched_beats_flat**: True
- **C5_matched_beats_root_fixed**: True
- **C6_oracle_headroom_small**: True
- **C7_deterministic**: True
- **C8_external_review**: BLOCKED

## What the experiment establishes
1. **When the learner family provably contains the generator, the ceiling disappears.** MATCHED reaches
   1.0000 / 1.0000, equal to the oracle searched on 400 clean labels.
2. **Coverage is the binding constraint.** Mismatched families stay at 0.5738 /
   0.5648 (stumps) and 0.7944 / 0.8125
   (root fixed), and a depth-2 tree at 0.7610 / 0.7258.
3. This explains the five prior negatives: OEC, OEC-2, SEL-1/2 and MEC-1 all operated with families that
   did not contain the generator, and their gains were partial.

## Limits
The MATCHED family contains the generator **by construction**; this is a designed-class coverage result,
not general intelligence, and the generator is narrow (two 3-bit groups, XOR, fixed tree shape).
See `COV1_LIMITATIONS.md`.