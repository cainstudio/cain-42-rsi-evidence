# SAMP-1 — the sample frontier, and where selection stops being needed

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL** · **Verdict: `SAMPLE_FRONTIER_MAPPED`** · external review NOT OBTAINED · 0 model calls

Cells are salt A / salt B mean clean accuracy (200 fresh labels) at each fit budget.

| arm | 20 | 40 | 80 | 160 | 320 |
|---|---|---|---|---|---|
<tr><td>SRM</td><td>0.9872 / 0.9758</td><td>0.9992 / 0.9925</td><td>1.0000 / 1.0000</td><td>1.0000 / 1.0000</td><td>1.0000 / 1.0000</td></tr><tr><td>TT3</td><td>0.9214 / 0.9364</td><td>0.9936 / 0.9833</td><td>1.0000 / 1.0000</td><td>1.0000 / 1.0000</td><td>1.0000 / 1.0000</td></tr><tr><td>TREE2</td><td>0.7342 / 0.6997</td><td>0.7658 / 0.7664</td><td>0.7675 / 0.7856</td><td>0.7636 / 0.7786</td><td>0.7664 / 0.7583</td></tr><tr><td>PARITY3</td><td>0.7033 / 0.6578</td><td>0.7053 / 0.6764</td><td>0.7111 / 0.6692</td><td>0.7047 / 0.6736</td><td>0.7144 / 0.6808</td></tr><tr><td>LINEAR</td><td>0.7958 / 0.7639</td><td>0.8106 / 0.7731</td><td>0.8297 / 0.7911</td><td>0.8419 / 0.7928</td><td>0.8347 / 0.7756</td></tr>

## Hypotheses
- **S1_saturates_at_320**: True
- **S2_table_fails_at_20**: True
- **S3_selection_tracks_best**: True
- **S4_monotone_gain_for_tt3**: True
- **S5_deterministic**: True
- **S6_external_review**: BLOCKED

## What the experiment establishes
1. **Selection tracks the best class at every budget** (S3): SRM is within 0.03 of the best of the four
   classes at 20, 40, 80, 160 and 320 labels on both salts.
2. **The table needs labels; selection does not** (S2): at 20 labels SRM beats always-table by
   +0.0658 / +0.0394, because it can
   fall back to a simpler class when the table is still noise-dominated.
3. **Saturation** (S1) and **monotone gain for the table** (S4) hold; determinism holds (S5).
4. The frontier is therefore a **label-budget** phenomenon, not a class-identity one: the expressive class
   is the best arm once ~40 labels exist, and selection is what protects the low-budget end.

## What this does not show
Nothing here is a claim about intelligence: the targets, classes and noise are designed. It is a measured
sample-complexity result for four fixed learners, with a two-salt replication.

## Limits
Constructed targets; 40-label hold-out at every budget; engine withheld; no external reviewer.