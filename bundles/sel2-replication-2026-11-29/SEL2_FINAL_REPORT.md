# SEL-2 — replication confirms the correction

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL** · **Verdict: `REPLICATION_CONFIRMED`** · external review NOT OBTAINED · 0 model calls

| salt | FIRST40 | ALL160 | MARGIN | PAIRED | FIXED_TREE2 | ORACLE |
|---|---|---|---|---|---|---|
<tr><td>50f4fa1d</td><td>0.7598</td><td>0.7554</td><td>0.7598</td><td>0.7598</td><td>0.7042</td><td>0.7629</td></tr><tr><td>e1258977</td><td>0.7733</td><td>0.7827</td><td>0.7798</td><td>0.7727</td><td>0.7300</td><td>0.7873</td></tr>

Oracle headroom: **+0.0031 / +0.0046**.
Every real policy over the two-mechanism control: **+0.0512 / +0.0427**.

## Hypotheses
- **R1_little_headroom**: True
- **R2_no_harm**: True
- **R3_margin_not_worse**: True
- **R4_deterministic**: True

## What replication establishes
SEL-1's two claims survive fresh salts: selection headroom is negligible (0.0031 / 0.0046 now, 0.0169 /
0.0161 before), and adding the verified composition never harms (all policies 0.043–0.051 above the
two-mechanism control). OEC-2's salt-A "growth harm" is therefore not a stable property of the library.
The confirmatory threshold is met, so this is the first **positive** result in the line — a positive
result about a **correction**, not about intelligence.

## Limits
Constructed microcosm; same code as SEL-1; library given; no external reviewer; engine withheld.