# CAIN-42 Evolution 158 — Forensic Baseline

**Generated:** `2026-11-23T16:25:49Z` · **HEAD:** `18da41b4b6e52a9c7dca98fdc6d19874cb6e4773` · **Organization:** FIRME AI CORPORATION

**Public Scientific Classification:** **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL.**

This forensic baseline audits the live repository, experiment outputs, signed manifests, verifiers, running services, and public surfaces prior to E158 confirmatory execution. Historical failures are preserved intact and never silently overwritten.

## Answers to the 11 Mandatory Forensic Questions

| # | Question | Finding | Classification |
|---|---|---|---|
| 1 | Did E155 colony-vs-single experiments execute? | **NO.** Preregistered + Amendment 1 exist; `artifacts/e155/development` does not exist; `/root/.cain-e155/run.out` is 0 bytes. Queued behind E152/E156. | `UNVERIFIED` |
| 2 | Did E156 produce implementation changes & verified evidence? | **NO (still running).** Preregistration & sealed Claude forecast exist; `run_confirm.py` is actively running in `/tmp/e156run` (`nobody`, `unshare -n`); `artifacts/e156/raw/run.json` absent. | `UNVERIFIED` |
| 3 | Did E157 implement its architecture & complete experiments? | **YES (bounded, PARTIAL).** 21/24 gates PASS, 3 PARTIAL, `NOT_PROMOTED_AS_RSI`. G1 sweep beat G0 (+0.0477, p=7.25e-10) in constructed microcosm; G2 efficiency-only by construction; **G3 rejected**; memory/collective/transfer/public-data negative. | `PARTIALLY_VERIFIED` |
| 4 | Do APEX G0–G5 results correspond to executable successor source changes? | **NO.** Direct code audit of `cain/cain2027/unified/apex_kernel.py` confirms G0–G5 accumulated in-memory symbolic DSL macros (`Library()`) + one `causal_policy` swap at G1, with zero generated Python source files or unified source diffs. | `PARTIALLY_VERIFIED` |
| 5 | Do APEX G0–G5 each have immutable parent lineage? | **PARTIAL.** `arch_reg` records `parent_id` and `library_digest` (exact rollback verified at G3), but `policy_digest` is a synthetic label hash (`sha256(f"g{g}:{len(inherited_ids)}")`), not an executable source-file hash. | `PARTIALLY_VERIFIED` |
| 6 | Was E147's proposer bottleneck addressed? | **PARTIAL / UNSOLVED FOR COMPOUNDING RSI.** E147 (`+0.0035`, p=0.175) INCONCLUSIVE; E150 quality chain 0/3; E151 0/8 code gens; E152 LF1 dev precision-only; E157 G1 beat random in a narrow microcosm while G3 failed. | `PARTIALLY_VERIFIED` |
| 7 | Was E148 replication repeated successfully? | **MIXED / NOT_PROMOTED.** E149 replicated discoveries/block (+1.285, 95% CI [0.990, 1.580], p=3.42e-14) on a separate host, but cost-aware reward failed strongly (-0.0430, p=1.95e-24) due to +42% query cost. E148 withdrawal also broke E148's original verifier. | `PARTIALLY_VERIFIED` |
| 8 | Did the current 48-hour soak complete and pass its final verifier? | **NO (in progress).** `cain-mr-soak-48h-2026-11-22.service` started 2026-11-22T13:24Z (~27h/48h elapsed, checkpoint 26, height 585031, 0 divergences, 73 faults/restarts, 369 unexpected check errors). Cannot declare PASS. | `UNVERIFIED` |
| 9 | Does the newest public snapshot match deployed repository HEAD? | **LAGS BY 1 COMMIT + CRON CHURN.** `e157-snapshot.json` pins `e432fd227` (pre-seal E157 commit) vs HEAD `18da41b4b6e5` (`404b6060c` + live cron updates). | `PARTIALLY_VERIFIED` |
| 10 | Did Anthropic API calls actually occur? | **YES.** 43 real OK API requests ($0.5854 est. USD) across E154, E156 forecast, E157, and E158 dev code arm with real `msg_*` request IDs. | `VERIFIED` |
| 11 | Were any external benchmarks or third-party reproductions completed? | **NO (0 official, 0 third-party).** E139 audited 8 external benchmarks (0/8 completed, 8/8 BLOCKED). Local public archives (`arc_agi_2_main.zip`, `cladder-v1-questions.json`, `HumanEval.jsonl.gz`) exist on disk for honest local public-split probes in E158. | `BLOCKED` |

## Preserved Historical Failures & Errata

- **E126 seed-127**: Invalidated run preserved at `artifacts/e126/env_seed127_invalidated`.
- **E136 tier-12**: 0/6 campaign solve ceiling preserved.
- **E145**: RSI mean -0.029 (no improvement).
- **E146**: 1/96 promoted candidate later identified as false positive; H1 INCONCLUSIVE.
- **E147**: Proposer bottleneck (+0.0035, p=0.175, INCONCLUSIVE).
- **E148 / E149**: E148 replication failed sign-test; E149 replicated discoveries but failed cost-aware reward (`-0.0430`); `NOT_PROMOTED`.
- **E150**: Errata 5 discloses 43% compute saving was guaranteed by configuration and discovery non-inferiority 95% CI `[-7.2, +0.9]` crosses the margin; quality chain 0/3; `NOT_PROMOTED`.
- **E151**: 0/8 self-written procedure generations accepted; `NOT_PROMOTED`.
- **E157**: G3 rejected (`-0.0187` vs G2); memory M2–M5 worse than M0; collective worse than single (`-0.0201`); transfer worse than scratch (`-0.0360`); public-data check negative (`0.9214` vs random `0.9307`); `NOT_PROMOTED_AS_RSI`.
- **E158 dev code arm (`code_dev.py`)**: 16 real `claude-sonnet-5-5` calls (`$0.24786`) ran prior to E158 preregistration; G1 val gain `+0.0188` (p=`0.223`) and G2 val gain `+0.0325` (p=`0.0585`) both missed p<0.05 (0/2 accepted on dev validation). Preserved honestly in `algorithm_candidates.json` and `anthropic_request_ledger.jsonl`.
