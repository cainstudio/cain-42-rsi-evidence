# SYNTH-1 — synthesised improvement operator

**Verdict: PARTIAL** · gates 7/8 · AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL

- salt commitment: `173603ed26514b119bb28cb7fe417327d4ab6bb78abe155f6842159bed1f7992`
- worlds per family: 24 x 2 sealed salts
- wall seconds: 372.3
- 0 model calls

## Sealed accuracy by arm (mean over both salts)

| family | SCAN2 | PEEL | SYNTH | RANDOM_T | EQUAL |
|---|---|---|---|---|---|
| D3 | 0.7296 | 0.8494 | 0.9596 | 0.8364 | 0.8602 |
| D4 | 0.7474 | 0.9392 | 0.9492 | 0.9336 | 0.7878 |
| D5 | 0.7231 | 0.8798 | 0.9388 | 0.8819 | 0.7708 |
| DNF2 | 0.9996 | 0.8624 | 0.9019 | 0.8655 | 0.9996 |
| MTEST | 0.7461 | 0.8611 | 0.9648 | 0.8589 | 0.9041 |
| P5 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 |
| PARITY3 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 |
| XFER | 0.7201 | 0.8659 | 0.9062 | 0.8607 | 0.7843 |

## Hypotheses

| id | result |
|---|---|
| H10_governance | PASS |
| H11_null_collapses | PASS |
| H12_no_regression_dnf2 | FAIL |
| H1_synth_beats_scan2_D3 | PASS |
| H2_synth_beats_equal_D3 | PASS |
| H3_synth_beats_random_D3 | PASS |
| H4_primitive_load_bearing | PASS |
| H4b_synth_beats_scan2_D4 | PASS |
| H5_meta_synth_beats_select | PASS |
| H6_inheritance_compounds | FAIL |
| H7_no_regression_core | PASS |
| H8_transfer | PASS |
| H9_continuity | PASS |

## Costs (fits)

| family | SYNTH | EQUAL |
|---|---|---|
| D3 | 89.8 | 88.7 |
| D4 | 79.2 | 79.0 |
| D5 | 98.9 | 98.9 |
| DNF2 | 36.9 | 47.6 |
| MTEST | 90.7 | 89.6 |
| P5 | 10.0 | 31.0 |
| PARITY3 | 10.0 | 31.0 |
| XFER | 98.5 | 98.5 |

## Level 2 (meta) — 12 = 12 world evaluations

- M_SELECT (declared operators): 0.8611
- M_SYNTH (adds the synthesised primitive): 0.9796

## Level 3 (compounding) — 12 = 12 operator evaluations

- INHERIT (seeded with the generation-1 operator): 0.9219
- FRESH (full fragment space): 0.8724

- shuffled-label null: 0.5156
- governance: {"chain_valid": true, "cross_tenant_isolated": true, "duplicate_refused": true, "read_no_authority": true, "replay_refused": true, "tamper_detected": true}
- restart identical: True
