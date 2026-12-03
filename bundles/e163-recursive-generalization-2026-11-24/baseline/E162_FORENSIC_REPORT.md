# E162 Forensic Baseline (E163 Phase A)

Generated 2026-11-24T00:46:57Z. No result below is inferred: every line is read from the repository or a process table.

## Repository state
- Branch `evolution-79`, HEAD `7d9fa6dff5acc7652bd7a19b4c9ac15f36880e43`; working tree dirty: `True`.
- E162 commits:
```
a68364b74 E162 published: no generalization breakthrough (H1/H2/H3/H4/H6/H7/H9 FAILED; H8/H11/H13/H15 SUPPORTED); signed bundle verifier 18/18, 7/7 tamper rejected; E161 overclaims corrected on all homepages
2b6daff36 E162: bundle builder, standalone verifier (18/18, 96 stats recomputed, 7/7 tamper rejected), security suite 11/11, gated publisher
8e562af31 E162 interim results: transfer H1/H2/H6 FAILED (LODO promoted nothing; pooled selection reproduced negative transfer), H9 FAILED (CLADDER -26.4 pts under meaning-preserving rewording), H11 + H15 SUPPORTED
bab7ed31d E162 Phase 3-4 code: protected targets, selection pipeline, protected evaluator, proposer experiment, H9 rewording test (committed before running)
ada06a660 E162 Phase 1-2: forensic baseline of E161 + frozen preregistration (sha afd86b17a4aa0544)
```

## What exists
- `artifacts/e162/` — 104 files; manifest Merkle root `c5a2f7fbe6c25211be3b82e6a387bed361c065653a018aae37547080bb611147` built 2026-11-24T00:31:11Z.
- The E162 bundle verifier returns **0** (18/18 checks passed).
- E161 verifier returns **1** (OVERALL: FAIL).

## What is missing
The manifest `missing_at_build` list is `[]`.

`artifacts/e162/proposer_raw.json` exists: **True**. The proposer process is running: **False**
(no process). Its governance log has 21021 lines
(9558696 bytes).

The bundle was rebuilt after the proposer experiment finished: nothing is missing from the signed bundle.

**Consequence:** The completed proposer experiment reports **P1 0 vs P0 0 verified improvements**; E162's H3 is FAILED. E162 therefore does **not** establish recursive improvement of the improver.

## Reconciliation of E162's reported statistics
The signed transfer results reproduce from the bundle's raw scores (the verifier recomputes 96 statistics
with 0 mismatches). The verdicts are:
```
{
 "H1": "FAILED",
 "H2": "FAILED",
 "H3": "FAILED",
 "H4": "FAILED",
 "H5": "NOT RUN",
 "H6": "FAILED",
 "H7": "FAILED",
 "H8": "SUPPORTED",
 "H9": "FAILED",
 "H10": "BLOCKED",
 "H11": "SUPPORTED",
 "H12": "NOT RUN",
 "H13": "SUPPORTED",
 "H14": "NOT RUN",
 "H15": "SUPPORTED"
}
```
The pooled sealed transfer differences are:
```
{
 "G2_e159": 0.00613,
 "CM": -0.15998,
 "SB": -0.12789,
 "C_pool": -0.03895,
 "C_lodo": 0.0,
 "C_robust": 0.0,
 "C_shift": -0.038,
 "C_combo": 0.0
}
```
So the negative transfer finding is internally consistent. It does not test the proposer.

## Did E162 test improvement of the proposer?
**Yes, and it failed.** The completed proposer experiment reports P1 0 vs P0 0 verified improvements. H3 is FAILED and H4 is FAILED; H13 is SUPPORTED only as a mutation-vs-random comparison, not as recursive improvement.
The code exists (`cain/cain2027/e162/proposers.py`) and the gates G7/G8/G9 are `{'G7': {'status': 'PASS', 'evidence': 'proposer benchmark'}, 'G8': {'status': 'PASS', 'evidence': 'H3 evaluated'}, 'G9': {'status': 'PASS', 'evidence': 'P0..P5 lineage recorded'}}`.

## Did E162 test unseen-family generalization with independent generators?
Partially. It evaluates on five protected families (E158 packing/realdata on fresh salts plus three new
families) with a process-separated evaluator. It does **not** use an independently written generator or an
external benchmark. The E162 report says so.

## Controls
Compute is matched per campaign in the proposer code, but the proposer experiment did not finish, so no
matched proposer comparison exists in the signed evidence. The transfer experiment has fixed task counts
and paired statistics; the evaluator is process-separated on one host, not external.

## Publication
```
{
 "clawx_evidence_dir": true,
 "snapshot_clawx": true,
 "snapshot_frontend": true,
 "homepage_block_clawx": true,
 "homepage_block_studio": true,
 "hf_e162": false
}
```
E162 is published on the three web surfaces (clawx evidence directory, studio and mcpgate mirrors, snapshots, homepage blocks). The Hugging Face index does not mention E162 at this check; that surface is not verified.

## E163 consequence
E163 must (1) preserve E162 unchanged, (2) not cite E162 as an RSI result, and (3) actually run the
proposer-level comparison E162 left open or failed, with a sealed unseen-family endpoint and a
compute-matched control. E163 does that in `cain/cain2027/e163/`, and additionally tests whether a
validation-aware improver or complementary integration can beat the frozen proposer.
