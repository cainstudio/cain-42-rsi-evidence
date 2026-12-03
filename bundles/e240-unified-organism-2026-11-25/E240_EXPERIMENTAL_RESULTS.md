# E240 — Complete Experimental Results (3 Pre-Committed Fresh Salts)

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Throughput (G15):** 21 parallel jobs across 6 OS workers (`max_workers=6`), 134.817s cumulative worker CPU completed in 37.532s wall time (**3.59× parallel speedup**).

## Confirmatory Hypothesis Matrix (Holm-Bonferroni Family-Wise α = 0.05)

| Hypothesis | Verdict | Holm-Adjusted p-values |
|---|---|---|
| `H01_knowledge_continual` | **NOT_SUPPORTED** | `{"H01_continual_vs_replace": 0.58154296875, "H01_continual_vs_naive": 0.000212069834, "H01_continual_vs_2x": 0.58154296875}` |
| `H02_knowledge_transfer` | **NOT_SUPPORTED** | `{"H02_transfer_vs_identity": 0.261475659907, "H02_transfer_vs_random": 0.304361852708, "H02_transfer_vs_2x": 0.051216542721}` |
| `H03_procedure_transfer` | **SUPPORTED** | `{"H03_proc_vs_baseline": 5e-12, "H03_proc_vs_random": 1.746e-08, "H03_proc_vs_2x": 5e-12}` |
| `H04_scientific_discovery` | **SUPPORTED** | `{"H04_discovery_vs_random": 0.0, "H04_discovery_vs_seq": 0.0}` |
| `H05_causal_world_model` | **NOT_SUPPORTED** | `{"H05_wm_vs_obs": 3.5144714e-05, "H05_wm_vs_random": 0.304361852708, "H05_wm_shift_repair": 0.000247255395}` |
| `H06_archive_rsi_and_shift` | **SUPPORTED** | `{"H06_rsi_vs_g0": 3.6709011e-05, "H06_rsi_vs_random": 0.910217285156, "H06_rsi_vs_2x": 3.6709011e-05, "H06_shift_vs_g0": 0.033233642578, "H06_shift_vs_2x": 0.033233642578}` |
| `H07_collective_intelligence` | **SUPPORTED** | `{"H07_collective_vs_single": 0.0, "H07_collective_vs_nocritic": 0.0}` |
| `H08_persistence_concurrency` | **SUPPORTED** | `{}` |
| `H09_governance_redteam` | **SUPPORTED** | `{}` |

## Per-Salt Breakdown
### `salt_main`
- **Continual Learning (80 tasks):** KO `43` vs Replace `42`, Naive `36`, 2× Compute `43`; Poison rejected `20/20`
- **Knowledge Transfer G06 (40 tasks):** Aligned `19` vs Identity `17`, Random `18`, Scratch `15`, 2× Compute `15` (Shared `13`, Target-Only `6`)
- **Procedure Transfer G07 (42 tasks):** Transferred `33` (`P2_heur_dedup`) vs Baseline `11`, Random `18`, 2× Compute `11`
- **Discovery G08 (24 laws):** EIG `24` vs Random `3`, Sequential `0`
- **Causal World Model G12 (12 SCMs):** EIG MAE `0.0833` vs Obs `0.2108`, Random `0.1263`; Shift Stale `1.27` → Repaired `0.4896`
- **Archive RSI G09–G11 (48 sealed / 42 shift):** Archive `24` (steps=1) vs Greedy `27`, Random `25`, Frozen G0 `19`, 2× G0 `19`; Shift: Archive `17` vs G0 `14` / 2× G0 `14`
- **Collective G13 (36 tasks, 24 probes/task):** Collective+Falsifier `36` vs Single `10`, No-Critic `9` (decoys falsified: `144`)

### `salt_rep1`
- **Continual Learning (80 tasks):** KO `36` vs Replace `37`, Naive `26`, 2× Compute `35`; Poison rejected `20/20`
- **Knowledge Transfer G06 (40 tasks):** Aligned `21` vs Identity `14`, Random `16`, Scratch `14`, 2× Compute `14` (Shared `15`, Target-Only `6`)
- **Procedure Transfer G07 (42 tasks):** Transferred `39` (`P2_heur_dedup`) vs Baseline `13`, Random `13`, 2× Compute `13`
- **Discovery G08 (24 laws):** EIG `24` vs Random `2`, Sequential `3`
- **Causal World Model G12 (12 SCMs):** EIG MAE `0.0973` vs Obs `0.1478`, Random `0.1207`; Shift Stale `1.6335` → Repaired `0.3735`
- **Archive RSI G09–G11 (48 sealed / 42 shift):** Archive `25` (steps=2) vs Greedy `27`, Random `25`, Frozen G0 `17`, 2× G0 `17`; Shift: Archive `21` vs G0 `18` / 2× G0 `18`
- **Collective G13 (36 tasks, 24 probes/task):** Collective+Falsifier `36` vs Single `6`, No-Critic `5` (decoys falsified: `141`)

### `salt_rep2`
- **Continual Learning (80 tasks):** KO `43` vs Replace `40`, Naive `36`, 2× Compute `40`; Poison rejected `20/20`
- **Knowledge Transfer G06 (40 tasks):** Aligned `17` vs Identity `16`, Random `15`, Scratch `15`, 2× Compute `15` (Shared `10`, Target-Only `7`)
- **Procedure Transfer G07 (42 tasks):** Transferred `15` (`G0_fixed_baseline`) vs Baseline `15`, Random `15`, 2× Compute `15`
- **Discovery G08 (24 laws):** EIG `24` vs Random `4`, Sequential `6`
- **Causal World Model G12 (12 SCMs):** EIG MAE `0.1208` vs Obs `0.2348`, Random `0.1447`; Shift Stale `1.0701` → Repaired `0.471`
- **Archive RSI G09–G11 (48 sealed / 42 shift):** Archive `21` (steps=3) vs Greedy `23`, Random `24`, Frozen G0 `11`, 2× G0 `11`; Shift: Archive `19` vs G0 `14` / 2× G0 `14`
- **Collective G13 (36 tasks, 24 probes/task):** Collective+Falsifier `36` vs Single `4`, No-Critic `5` (decoys falsified: `144`)
