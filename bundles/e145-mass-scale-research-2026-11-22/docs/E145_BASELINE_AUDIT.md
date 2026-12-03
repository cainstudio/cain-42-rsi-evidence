# E145 baseline audit (Phase 0)

Generated 2026-11-22 13:35Z by `python3 scripts/evolution145/build_baseline.py` (read-only; engine databases opened
`mode=ro`). Machine-readable: `artifacts/e145/baseline_manifest.json`, `artifacts/e145/public_surface_inventory.json`,
`artifacts/e145/resource_capacity.json`. Input file hashes and per-store content digests are in the manifest.

**Status line:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL. **E145 experiments completed so far: 0.** No E145 code,
engine, preregistration or public block exists yet.

## 1. Repository

- Repository `/root/cain-studio-platform`, branch `evolution-79`, HEAD `f19a1ba8b` at generation (moved from
  `718750a3c` during the audit — the E144 session is committing concurrently). Working tree has ~235 modified paths,
  almost all generated site data and live feeds owned by other sessions/cron jobs.
- **E144 is not finished.** Another session owns it (`EVOLUTION144_COORDINATION.md`); `docs/evolution/E144_FINAL_REPORT.md`
  does not exist yet. E145 must not build on E144 results until that report is committed. This audit reads E144
  artifacts but writes nothing under any E144 path.

## 2. Historical research stores (read-only)

| Store | Experiments | VERIFIED | PARTIAL | REJECTED | open (PREREG/RUNNING/PENDING) | FAILED | families | events window (UTC) |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| `/root/.cain-e141` (production, `cain-e141-research.service`) | 5,107 | 4,829 | 213 | 42 | 23 | 0 | 14 | 11-22 01:07 → live |
| `/root/.cain-e142` (sealed) | 2,053 | 1,588 | 377 | 53 | 26 | 9 | 8 | 11-22 02:53 → 06:01 |
| `/root/.cain-e143` (isolated) | 16 | 10 | 0 | 0 | 6 | 0 | 1 | 11-22 11:14 → 12:25 |
| `/root/.cain-e144` (isolated, in progress) | 21 | 18 | 0 | 0 | 3 | 0 | 3 | 11-22 11:59 → live |
| **Total** | **7,197** | **6,445** | **590** | **95** | **58** | **9** | | |

(E141 grows while it runs; the counts are as of generation.)

Checks performed:

- **No cross-store double counting:** experiment-ID overlap between every pair of stores is 0.
- **No duplicate units inside a store:** 0 rows share (family, params, seed).
- **Concentration (do not read the total as 7,197 independent hypotheses):** 3,190 of the 5,107 E141 experiments
  (62%) are `rsi_search`, and all of them ask one preregistered question ("does the dev-selected child beat its
  frozen parent on evaluator-held-out tasks at equal node budget?") on successive candidate generations. Each is a
  legitimate paired test with a frozen-parent and random-child control. Of the 3,187 candidates, 13 were ACCEPTED and
  3,174 REJECTED. E145 counts this as one research family, not 3,190 separate findings.
- **E143 engine stalled:** it has no supervisor, 10/40 verified against its stopping rule, and 5 rows orphaned in RUNNING
  (consistent with the E144 session's correction `6a48b355c`). Its publisher (cron `*/2`) is still serving
  `/e143-constellation.json` correctly. E143 has no final bundle.
- Event verification states in E141: 8,011 VERIFIED events, 20,958 UNVERIFIED (worker-side progress events, not results).

## 3. Offline verifiers re-run (G1 input)

Run from clean copies in a scratch directory with `python3 -I`, no CAIN imports:

| Bundle | Result |
|---|---|
| `clawx-site/evidence/e141-continuous-research-engine-2026-11-22/verify_e141_offline.py` | **17/17 PASS** |
| `clawx-site/evidence/e142-open-world-discovery-2026-11-22/verify_e142_offline.py` | **16/16 PASS** |
| `clawx-site/evidence/e143-interim-2026-11-22/` — `SHA256SUMS` | **16/16 OK** |
| `clawx-site/evidence/e143-interim-2026-11-22/verify_e143_publication.py` | **7/7 PASS** |
| `clawx-site/evidence/e143-interim-2026-11-22/verify_e143_offline.py` | **cannot run on the interim bundle**: it expects a final `MANIFEST.json` that does not exist (E143 has no final export). The interim bundle is not misrepresented as final, but the verifier it ships doesn't apply to it. |
| `artifacts/e144-organism/verify_e144_organism.py` | **9/9 PASS** (exploratory O1–O5) |
| `artifacts/e144-organism/verify_e144_math.py` | **6/6 PASS** (exploratory O6) |

Integrity verification checks that the records weren't changed and recomputes their arithmetic. It is not
independent scientific validation, and none of these bundles has had an external reviewer.

## 4. Public surfaces

Each of `cainstudio.online/`, `clawx.click/` and `mcpgate.online/` returns 200 and carries the same four generated
evolution blocks: `CAIN-E140-ORGANISM-HERO`, `CAIN-E141-LIVE`, `CAIN-E142-RESULTS`, `CAIN-E143-CONSTELLATION`. There is
no E144 or E145 block yet. `/e143-constellation.json` and `/e143-publication-log.json` are live (flat names, because the
gateway's `/{slug}/{path}` proxy swallows subdirectories). `/e145-snapshot.json` returns 404 (expected). The Hugging
Face Space (`vicentenoriega/CAIN-42`) returns 200; its source is `integrations/huggingface-space/` (pages up to `e142.html`).
Each site's totals currently come from that evolution's own generated block, not from one canonical registry, so
Phase 10's "one registry" requirement is unmet today.

## 5. Capacity (the binding constraint)

- 8 vCPU, 30 GB RAM (~18 GB available), 161 GB free disk, **no GPU**.
- **Load average 14–19 on 8 cores at audit time.** The host is shared with the production gateway (2 instances),
  billing, accounts, the E141 engine, two E124 daemons, the E144 engine, peer test suites, and the 48 h multi-region
  soak (`cain-mr-soak-48h-2026-11-22`, ends ~11-24 13:27Z).
- The production engine has averaged 2.35 live workers (max 3) and 67% CPU over 1,424 samples, and it gates itself at
  `max_load_per_core 1.6` (≈12.8 load). At the current load, any new E145 engine using the same gate would be paused.
- Model access: `ANTHROPIC_API_KEY` is present in `.env`; the production engine's `paid_api_budget_usd` is **0**.
  No spending was authorized for E145. Local models: the small CPU transformers used in E71–E79 (≤0.5B parameters).

**Implication for the 2,000-unit target:** E141 produced ~5,100 units in ~12.5 h with ≤3 workers, so the throughput
exists in principle. But at the current load, and with the soak running, an E145 engine would have to be paced and
would compete with production. Whether 2,000 units are reached is reported as measured, never projected.

## 6. Research families available vs. requested (24 in spec)

Implemented in prior engines (with raw rows): rsi_search, rsi_meta, world_model_grid, world_model_frontier, ow_model,
ow_goal, ow_explore, ow_transfer, ow_rsi, calibration_shift, calibration_iw, causal_backdoor, goal_discovery,
continual_drift, safety_killswitch (E141/E142); rsi143 (E143); e144_director/selfmodel/meta and exploratory O1–O6 (E144).
That is ~15 distinct scientific families. Not yet implemented: counterfactual reasoning, catastrophic forgetting,
long-horizon planning, algorithm discovery (beyond rsi_search), software engineering, multi-agent specialization,
memory-poisoning resistance, resource-efficient research, adversarial robustness as experiment families. Official
benchmarks (ARC-AGI-1/2/3, SWE-bench, OSWorld, METR): **NOT TESTED** in any of E141–E144.

## 7. Decisions recorded for E145

1. Wait for `E144_FINAL_REPORT.md` before preregistering E145 hypotheses that depend on E144 outcomes.
2. Reuse the E141 engine architecture (durable SQLite queue, evaluator-held-out salt, signed events, supervisor) as an
   isolated instance `/root/.cain-e145`, and extend it. Build no second engine.
3. Never restart `cain-e141-research`, never kill `e141.worker` by name, and never touch E142–E144 state.
4. Paid API spend stays $0 unless the owner sets a budget.
