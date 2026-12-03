# CLASSEL — the expressive class generalises, so class identity was the wrong question

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL** · **Verdict: `NOT_SUPPORTED`** · external review NOT OBTAINED · 0 model calls

| salt | SRM | ALWAYS_LINEAR | ALWAYS_TREE2 | ALWAYS_TT3 | ORACLE | declared-class match |
|---|---|---|---|---|---|---|
<tr><td>d6c61b46</td><td>1.0000</td><td>0.8264</td><td>0.7800</td><td>1.0000</td><td>0.9750</td><td>0.611</td></tr><tr><td>bdbf2c22</td><td>1.0000</td><td>0.8317</td><td>0.7969</td><td>1.0000</td><td>0.9869</td><td>0.667</td></tr>

## Hypotheses
- **E1_class_selected**: False
- **E2_within_oracle**: True
- **E3_beats_fixed_tree**: True
- **E4_no_truth_table_overfit**: False
- **E5_deterministic**: True
- **E6_external_review**: BLOCKED

## What the experiment found
1. **Selection by held-out accuracy works** (E2, E3 pass): SRM reaches 1.0000 /
   1.0000, against 0.7800 / 0.7969 for always-tree2.
2. **The full 3-bit table does not overfit at this sample size** (E4 FAIL). With 120 labels there are
   roughly 15 rows per pattern, so it recovers the target exactly. My complexity prior was wrong.
3. **"Did it choose the right class?" is the wrong metric** (E1 FAIL): the table represents linear and
   parity targets exactly, so it is chosen even when the generator's family differs. SRM also beats a
   class-given ORACLE (0.9750) because the oracle is constrained and the selector is not.
4. Determinism holds on both salts.

## Where this leaves the line
Coverage is the ceiling (COV-1); the partition is passively discoverable (COV-2); and with enough labels
the expressive class generalises, so "class discovery" is not a further bottleneck at this scale. The
remaining honest target is **sample efficiency**, not class identity.

## Limits
Constructed targets; 6 features; 120 labels; 2 salts on one host; engine withheld; no external reviewer.