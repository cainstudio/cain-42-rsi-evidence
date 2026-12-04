# PWR-1 - the block budget of the RSI record

Verdict: `BLOCK_BUDGET_MAPPED` (6/6)

BLV-1's cluster-robust correction left the RSD-1 docket mostly underpowered. PWR-1 decomposes each contrast's variance and solves for the number of independent blocks that 80% power at a 5-point SESOI would require.

Median required blocks across the 50 contrasts: **79** (max 1496). Reachable: J<=12: 12, J<=24: 15, J<=48: 20, J<=500: 33, J<=96: 26. By source: CMP-1 median 677 (between-share 1.0), META-1 median 27 (between-share 0.9719), PRS-1 median 13 (between-share 0.0), XGR-1 median 708 (between-share 1.0).

The mechanism: where block-to-block variance dominates, more pairs per block do not help; only more independent blocks do. PRS-1 and META-1 are reachable with a few dozen blocks; CMP-1 and XGR-1 would need hundreds to ~1,500 because their between-block share is near 1.0 (Spearman between share and log J*: 0.8703). PRS-1's budget ranks its contrasts the same way on both salts (rho 0.9 over 5 pairs).

AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL
