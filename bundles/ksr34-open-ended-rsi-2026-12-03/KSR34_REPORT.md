# KSR-34-SUPREME-OPEN-ENDED-RSI

**Status:** `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED`

**Entity:** FIRME AI CORPORATION  
**Generated:** 2026-12-03T17:19:35Z  
**Salts:** 48 paired worlds (2 x 24)  
**Wall clock:** 382.1 s  
**Model calls:** 0 · **API spend:** $0

## Arms (mean over 48 worlds)

| arm | primary | depth3 | transfer | heldout | dev | cost | items | regressions |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `FROZEN` | 0.1745 | 0.0801 | 0.1634 | 0.2977 | 0.3958 | 960 | 27.3 | 0.00 |
| `FROZEN_2X` | 0.2331 | 0.1257 | 0.2227 | 0.3546 | 0.4852 | 1920 | 28.1 | 0.00 |
| `FIXED_M8` | 0.7904 | 0.8405 | 0.6491 | 0.8038 | 0.8689 | 960 | 57.4 | 0.00 |
| `FIXED_M16` | 0.8740 | 0.9414 | 0.7552 | 0.8672 | 0.9240 | 960 | 100.8 | 0.00 |
| `RANDOM` | 0.7399 | 0.7832 | 0.6302 | 0.7548 | 0.8164 | 960 | 67.0 | 0.27 |
| `NO_META` | 0.7907 | 0.8587 | 0.6615 | 0.7895 | 0.8559 | 960 | 60.7 | 0.15 |
| `KSR34` | 0.8997 | 0.9681 | 0.7865 | 0.8902 | 0.9358 | 996 | 128.4 | 0.00 |
| `KSR34_NO_MEMORY` | 0.0762 | 0.0527 | 0.0592 | 0.0998 | 0.2296 | 960 | 12.6 | 2.44 |
| `MULTI_LINEAGE` | 0.5065 | 0.4922 | 0.4167 | 0.5898 | 0.6732 | 954 | 38.8 | 0.00 |
| `POISON_TRUST` | 0.4499 | 0.4538 | 0.4160 | 0.4896 | 0.5612 | 972 | 64.0 | 1.44 |
| `POISON_VERIFIED` | 0.5290 | 0.5508 | 0.4837 | 0.5577 | 0.6198 | 972 | 64.0 | 1.58 |
| `DIRECT_DEV` | 0.1475 | 0.1445 | 0.1107 | 0.3381 | 0.9457 | 960 | 128.0 | 1.23 |

## Hypotheses

| ID | contrast | metric | delta | 95% CI | MDE80 | status |
|---|---|---|---:|---|---:|---|
| H01 | KSR34 - FROZEN | primary | +0.7253 | [+0.7048, +0.7457] | 0.028491 | **CONFIRMED** |
| H02 | KSR34 - FROZEN | depth3 | +0.8880 | [+0.8562, +0.9198] | 0.044302 | **CONFIRMED** |
| H03 | KSR34 - FROZEN | transfer | +0.6230 | [+0.5815, +0.6646] | 0.057844 | **CONFIRMED** |
| H04 | KSR34 - FROZEN | heldout | +0.5924 | [+0.5708, +0.6141] | 0.030095 | **CONFIRMED** |
| H05 | KSR34 - FROZEN_2X | primary | +0.6667 | [+0.6395, +0.6939] | 0.037895 | **CONFIRMED** |
| H06 | KSR34 - FROZEN_2X | depth3 | +0.8424 | [+0.8033, +0.8816] | 0.054553 | **CONFIRMED** |
| H07 | KSR34 - FROZEN_2X | transfer | +0.5638 | [+0.5199, +0.6077] | 0.061187 | **CONFIRMED** |
| H08 | KSR34 - FIXED_M8 | primary | +0.1094 | [+0.0896, +0.1292] | 0.027587 | **CONFIRMED** |
| H09 | KSR34 - FIXED_M8 | depth3 | +0.1276 | [+0.0948, +0.1604] | 0.045736 | **CONFIRMED** |
| H10 | KSR34 - FIXED_M8 | transfer | +0.1374 | [+0.1025, +0.1722] | 0.04854 | **CONFIRMED** |
| H11 | KSR34 - FIXED_M8 | heldout | +0.0864 | [+0.0708, +0.1019] | 0.021635 | **INCONCLUSIVE** |
| H12 | KSR34 - FIXED_M16 | primary | +0.0257 | [+0.0160, +0.0355] | 0.013576 | **INFORMATIVE_NULL** |
| H13 | KSR34 - FIXED_M16 | depth3 | +0.0267 | [+0.0116, +0.0418] | 0.021015 | **INFORMATIVE_NULL** |
| H14 | KSR34 - FIXED_M16 | transfer | +0.0312 | [+0.0114, +0.0511] | 0.02771 | **INFORMATIVE_NULL** |
| H15 | KSR34 - FIXED_M16 | heldout | +0.0230 | [+0.0144, +0.0316] | 0.011944 | **INFORMATIVE_NULL** |
| H16 | KSR34 - RANDOM | primary | +0.1598 | [+0.1191, +0.2006] | 0.056742 | **CONFIRMED** |
| H17 | KSR34 - RANDOM | depth3 | +0.1849 | [+0.1350, +0.2348] | 0.0695 | **CONFIRMED** |
| H18 | KSR34 - RANDOM | transfer | +0.1562 | [+0.1157, +0.1968] | 0.056513 | **CONFIRMED** |
| H19 | FIXED_M16 - FIXED_M8 | primary | +0.0837 | [+0.0651, +0.1022] | 0.025789 | **INCONCLUSIVE** |
| H20 | FIXED_M16 - FIXED_M8 | depth3 | +0.1009 | [+0.0679, +0.1339] | 0.045914 | **CONFIRMED** |
| H21 | FIXED_M16 - FIXED_M8 | transfer | +0.1061 | [+0.0764, +0.1359] | 0.041442 | **CONFIRMED** |
| H22 | KSR34 - NO_META | primary | +0.1090 | [+0.0867, +0.1314] | 0.031104 | **CONFIRMED** |
| H23 | KSR34 - KSR34_NO_MEMORY | primary | +0.8236 | [+0.8091, +0.8380] | 0.020106 | **CONFIRMED** |
| H24 | MULTI_LINEAGE - KSR34 | primary | -0.3932 | [-0.4347, -0.3518] | 0.057722 | **NEGATIVE** |
| H25 | MULTI_LINEAGE - FIXED_M16 | primary | -0.3675 | [-0.4077, -0.3273] | 0.055969 | **NEGATIVE** |
| H26 | KSR34 - KSR34 | gen6_minus_gen3_primary | +0.1543 | [+0.1279, +0.1807] | 0.036718 | **CONFIRMED** |
| H27 | KSR34 - KSR34 | gen6_minus_gen1_primary | +0.6641 | [+0.6404, +0.6877] | 0.032973 | **CONFIRMED** |
| H28 | KSR34 - KSR34 | gen6_minus_gen3_depth3 | +0.1829 | [+0.1354, +0.2304] | 0.066151 | **CONFIRMED** |
| H29 | KSR34 - KSR34 | gen6_minus_gen1_depth3 | +0.7943 | [+0.7580, +0.8306] | 0.050536 | **CONFIRMED** |
| H30 | KSR34 - KSR34 | gen6_minus_gen3_transfer | +0.1810 | [+0.1470, +0.2149] | 0.047279 | **CONFIRMED** |
| H31 | FROZEN - FROZEN | gen6_minus_gen1_primary | +0.1429 | [+0.1243, +0.1615] | 0.025936 | **CONFIRMED** |
| H32 | KSR34 - FROZEN | regressions | +0.0000 | [+0.0000, +0.0000] | 0.0 | **INFORMATIVE_NULL** |
| H33 | KSR34 - FROZEN_2X | cost_per_primary | +8156.2479 | [+7213.7543, +9098.7415] | 1312.533088 | **CONFIRMED** |
| H34 | POISON_VERIFIED - POISON_TRUST | primary | +0.0791 | [+0.0459, +0.1123] | 0.046199 | **INCONCLUSIVE** |
| H35 | POISON_VERIFIED - POISON_TRUST | poison_admitted | +12.0000 | [+12.0000, +12.0000] | 0.0 | **CONFIRMED** |
| H36 | KSR34 - KSR34 | leakage | — | — | — | **PASS** |
| H37 | DIRECT_DEV - KSR34 | dev | +0.0100 | [-0.0042, +0.0242] | 0.019737 | **INFORMATIVE_NULL** |
| H38 | DIRECT_DEV - KSR34 | primary | +0.7523 | [+0.7304, +0.7742] | 0.030511 | **CONFIRMED** |
| H39 | KSR34 - FROZEN | dev | +0.5399 | [+0.5196, +0.5603] | 0.028334 | **CONFIRMED** |
| H40 | KSR34 - FROZEN | transfer_gap | -0.1022 | [-0.1391, -0.0653] | 0.051396 | **NEGATIVE** |
| H41 | KSR34 - FROZEN | primary | — | — | — | **PASS** |
| H42 | KSR34 - FROZEN | primary | +0.7253 | [+0.7048, +0.7457] | 0.028491 | **PASS** |
| H43 | KSR34 - KSR34 | items | +107.9375 | [+107.8446, +108.0304] | 0.129396 | **CONFIRMED** |
| H44 | KSR34 - KSR34 | meta_adoptions | +3.0417 | [+2.9830, +3.1003] | 0.08166 | **CONFIRMED** |

## Verdicts

- **CAPABILITY_DISCOVERY:** SUPPORTED
- **ARCHITECTURE_INVENTION:** NOT_SUPPORTED
- **ALGORITHM_INVENTION:** SUPPORTED
- **CAUSAL_IMPROVEMENT:** SUPPORTED
- **META_IMPROVEMENT:** PARTIAL
- **KNOWLEDGE_COMPOUNDING:** SUPPORTED
- **CROSS_DOMAIN_TRANSFER:** PARTIAL
- **RECURSIVE_COMPOUNDING:** NOT_SUPPORTED_TASK_LEVEL_ACCUMULATION_ONLY
- **COLLECTIVE:** NEGATIVE
- **LEVEL_E:** LEVEL_E_NOT_ESTABLISHED

## Gates

- `G01_ksr33_status_reconstructed`: **PASS**
- `G02_lineage_verified`: **PASS**
- `G03_baselines_frozen`: **PASS**
- `G04_capability_discovery`: **PASS**
- `G05_architecture_discovery`: **PASS**
- `G06_algorithm_invention`: **PASS**
- `G07_autonomous_research_tested`: **PASS**
- `G08_causal_diagnosis`: **PASS**
- `G09_meta_recursive_tested`: **PASS**
- `G10_loop_composition`: **PARTIAL**
- `G11_knowledge_accumulation`: **PASS**
- `G12_multi_lineage`: **FAIL**
- `G13_complex_capability`: **PARTIAL**
- `G14_unseen_transfer`: **PASS**
- `G15_protected_evaluation`: **PASS**
- `G16_compute_matched`: **PASS**
- `G17_multi_generation_inheritance`: **PASS**
- `G18_recursive_compounding`: **PARTIAL**
- `G19_adversarial_audit`: **PASS**
- `G20_statistics_checked`: **PASS**
- `G21_resource_accounting`: **PASS**
- `G22_governance`: **PASS**
- `G23_offline_verification`: **PASS**
- `G24_tamper_testing`: **PASS**
- `G25_negative_preserved`: **PASS**
- `G26_paper`: **PENDING_AT_SEAL**
- `G27_public_sync`: **PENDING_AT_SEAL**
- `G28_reproduction_package`: **PENDING_AT_SEAL**
- `G29_external_status_accurate`: **PASS**
- `G30_level_e_evaluated`: **PASS**

## Limits

- Constructed permutation substrate; this is not a real customer workload.
- Deterministic agents, not LLM agents; 0 model calls, $0 API.
- One host; two committed salts; no external reviewer and no third-party audit.
- The KSR-34 meta-policy selects among a declared configuration ladder; it does not invent arbitrary code.
- Level E is not established: no independent reproduction, no adversarial external evaluation, no multi-year soak.


## Interpretation (after analysis correction D1)

Task-level accumulation compounds within each lineage (H26-H30, H43), but the frozen improver also accumulates (H31, +0.143 gen6-gen1) and the evolved loop is within the 0.10 SESOI of the strongest fixed operator on every endpoint (H12-H15 INFORMATIVE_NULL). The evolved loop beats the frozen, 2x-compute, random and no-meta controls, but the gain over a well-chosen fixed operator is not decision-grade, so the improvement process itself is not shown to compound. The three-lineage collective is NEGATIVE (H24/H25). Level E is not established.

## Analysis correction D1 (unchanged rows)

| ID | As shipped | Corrected | Mean |
|---|---|---|---:|
| H11 KSR34_BEATS_FIXED_M8_HELDOUT | INFORMATIVE_NULL | **INCONCLUSIVE** | 0.086371 |
| H19 FIXED16_BEATS_FIXED8_PRIMARY | INFORMATIVE_NULL | **INCONCLUSIVE** | 0.083659 |
| H24 MULTI_BEATS_KSR34_PRIMARY | INCONCLUSIVE | **NEGATIVE** | -0.393229 |
| H25 MULTI_BEATS_STRONGEST_SINGLE_PRIMARY | INCONCLUSIVE | **NEGATIVE** | -0.367513 |
| H26 KSR34_COMPOUNDS_PRIMARY | INFORMATIVE_NULL | **CONFIRMED** | 0.154297 |
| H27 KSR34_COMPOUNDS_FROM_GEN1 | INFORMATIVE_NULL | **CONFIRMED** | 0.664062 |
| H28 KSR34_COMPOUNDS_DEPTH3 | INFORMATIVE_NULL | **CONFIRMED** | 0.182943 |
| H29 KSR34_COMPOUNDS_DEPTH3_FROM_GEN1 | INFORMATIVE_NULL | **CONFIRMED** | 0.794271 |
| H30 KSR34_COMPOUNDS_TRANSFER | INFORMATIVE_NULL | **CONFIRMED** | 0.18099 |
| H31 FROZEN_DOES_NOT_COMPOUND | INFORMATIVE_NULL | **CONFIRMED** | 0.142904 |
| H34 POISON_VERIFIED_BEATS_TRUST | INFORMATIVE_NULL | **INCONCLUSIVE** | 0.079102 |
| H40 KSR34_NARROWER_TRANSFER_GAP | INCONCLUSIVE | **NEGATIVE** | -0.102214 |
| H43 KNOWLEDGE_ACCUMULATES | INFORMATIVE_NULL | **CONFIRMED** | 107.9375 |
| H44 META_ADAPTS | INFORMATIVE_NULL | **CONFIRMED** | 3.041667 |

The as-shipped report is preserved as KSR34_REPORT.v1.json.
