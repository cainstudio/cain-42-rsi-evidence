# E162 Forensic Baseline (Phase 1)

Generated 2026-11-23T22:04:43Z by `scripts/evolution162/forensic.py` (read-only).

**E161 offline verifier re-run:** `OVERALL: PASS` (exit 0).

| # | Topic | Status | Key figures | Source (SHA-256) |
|---|---|---|---|---|
| F1 | Unseen-domain code transfer (H6) | FAILED (preserved) | {"n": 160, "mean_diff": -0.04208, "p_one_sided_t": 0.8648733049589286, "packing_diff": -0.06507, "realdata_diff": -0.01909} | `artifacts/e161/unseen_code_transfer_report.json` (328dfc16eddf…) |
| F2 | Replication of H6 (H7) | FAILED (preserved) | {"n": 120, "mean_diff": -0.03581, "p_one_sided_t": 0.840865587459592, "replicated": false} | `artifacts/e161/independent_replication.json` (37353031902f…) |
| F3 | CLADDER v3 headline (H1/H3) | REPORTED; E161 increment NOT statistically established | {"v0_e158": 0.57178, "v1_e159": 0.5054, "v2_e160": 0.89053, "v3_e161": 0.89176, "v3_vs_v2_diff": 0.00123, "v3_wins": 98, "v2_wins": 85, "p_mcnemar_v3_vs_v2": 0. | `artifacts/e161/cladder_full_10560_report.json` (c75f80e928cc…) |
| F4 | ARC-AGI (H4/H5) | REPORTED; local public splits only | {"arc1_400_v3": 15, "arc1_400_n": 400, "arc2_120_v3": 0, "arc2_120_n": 120, "paired_240_v2": 4, "paired_240_v3": 5, "paired_240_p": 0.5} | `artifacts/e161/arc_v3_report.json` (d285619f76f1…) |
| F5 | H8 classification | RECLASSIFY | {"reported_verdict": "SUPPORTED", "reported_p": 0.0} | `artifacts/e161/experiment_summary.json` (97b9d5f6095f…) |
| F6 | Gate matrix | REPORTED | {"counts": {"FAIL": 0, "PARTIAL": 4, "PASS": 8, "PENDING": 0}, "overall": "PARTIAL"} | `artifacts/e161/E161_GATE_MATRIX.json` (2fa408cc2fe7…) |
| F7 | External LLM spend | REPORTED | {"usd": 0.0, "requests": 0} | `artifacts/e161/experiment_summary.json` (97b9d5f6095f…) |

## Readings

- **F1** The E159-derived G2 champion was worse than frozen G0 on both unseen domains; packing carries most of the loss.
- **F2** Same direction on a fresh salt. This is a same-host, same-team OS subprocess, NOT an external third-party reproduction.
- **F3** 89.18% is a reported local result. Nearly all of the gain arrived in E160 (v2 0.8905); E161 adds +0.12 points (98 vs 85, p=0.19), which is not an established improvement. E161's H1 compares v3 with v1 (0.5054), which is below E158's v0 (0.5718), so the H1 delta overstates progress relative to the original baseline. Per-type scores of 100% (e.g. backadj 1644/1644) are consistent with a rule engine keyed to CLADDER's templated questions; E162 must test template exploitation before treating this as causal reasoning.
- **F4** 15/400 (3.75%) on ARC-AGI-1 public eval and 0/120 on ARC-AGI-2; not official private-leaderboard results.
- **F5** H8 (vault, verifier, portal) is an engineering deliverable, reported as a statistical hypothesis with p=0. E162 counts it as engineering, not scientific support; E161 has 3 supported statistical hypotheses (H1, H2, H5), not 4.
- **F6** PARTIAL overall; G4 (CLADDER increment), G5 (ARC paired), G7 (transfer) and G8 (replication) PARTIAL.
- **F7** $0.00 and 0 requests recorded (an estimate field, labelled as such in the source).

## Ten questions

1. Implemented: code RSI, CLADDER v3, ARC DSL v3, governed sandbox, OMEGA SEAL (see capability_inventory.json).
2. Executed: all of the above have recorded runs.
3. Independently tested: E161 bundle re-verified offline here; OMEGA bundles re-verified.
4. Statistically supported: CLADDER vs v0/v1, ARC-1 400 vs v0. NOT: CLADDER v3 vs v2, ARC paired, unseen transfer.
5. Merely reported: H8 engineering; CLADDER template generality.
6. Blocked: official external benchmarks; external reproduction.
7. Unsuccessful: unseen-domain transfer (H6) and its replication (H7).
8. Reusable: E158 domains + code arm, E160 sandbox evaluator, E161 transfer harness, OMEGA SEAL.
9. Redesign: how improvements are selected (they overfit the development mixture).
10. Independently reproducible: offline verifiers yes; experiment reproduction by an outside party NOT COMPLETED.

Public claim audit: 9 statements flagged (public_claim_audit.json).

AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL
