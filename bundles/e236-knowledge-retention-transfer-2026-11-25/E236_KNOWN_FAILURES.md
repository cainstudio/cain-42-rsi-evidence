# E236 — Known failures and open defects inherited at the start of E236

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

Recorded 2026-11-25 before any E236 experiment. None of these was patched by E236. Signed evidence is never rewritten.

| # | Item | Evidence | Status |
|---|---|---|---|
| K1 | **E235 preregistered verdict NOT_SUPPORTED**: coverage 6/6 on the main salt, 5/6 on replication | `artifacts/e235/E235_RUN_REPORT.json`; verifier 38/38 re-run from a clean copy by this session | Carried into E236 Track B (c8): guaranteed coverage or abstain, 3 fresh salts |
| K2 | E235 transfer reaches **0/20 target-only** tasks on both salts | E235 final report | Carried into E236 H-B5/H-B6 (target-side learner) |
| K3 | E235 deviation D1: `run.py` edited after the freeze; pre-edit file unrecoverable | `E235_DEVIATIONS.json` | Disclosed; E236 freezes the engine SHA-256 in the preregistration |
| K4 | E235 deviation D2: three earlier attempts consumed permits and left no saved stdout | `E235_DEVIATIONS.json` | E236 runners must write their log before the first stage |
| K5 | **E235 erratum**: `E235_FINAL_IMPLEMENTATION_REPORT.md` in the sealed bundle says "14 tamper fixtures"; the published count is 15/15 | Found by peer session c8 | Recorded here; the bundle is not resealed |
| K6 | **e165-self-improver-breakthrough-2026-11-24 (OMEGA-000000101) no longer verifies**: candidate diffs were replaced by `WITHDRAWN.md` after sealing (source-withdrawal rule), so its Merkle root, unlisted-file check and diff checks fail | `artifacts/agi-rsi-audit/VERIFIER_RERUN.json` (61/62 pass) | Open. The seal certified the bundle as it was at sealing time. A record-level re-issue is needed; not done by E236 |
| K7 | **e154-claude-research-phase1 claim/data MISMATCH**: published request, spend and token numbers do not match its own snapshot | `artifacts/agi-rsi-audit/MODEL_AUDIT_opus.json` | Open; listed for correction |
| K8 | Number mismatches flagged by the model audit in e132, e135, e145, e146, e152, e154-r2, e160, e169, e174, e184, e188, e196, e205 | same | Leads only (model audit is not a verifier); not re-checked by E236 |
| K9 | E235 items never tested: multi-generation RSI with controls (D-V), learning-procedure transfer (D-VI-B), depth-matched arm (D-VI-depth), **permanent retention suite (D-VII)**, persistent scheduler (D-VIII), revocation/rollback drill (D-IX-revoke) | `E235_ACCEPTANCE_REGISTRY.json` | D-V → Track D/E (c8); D-VI-B → H-B5/B6 (c8); D-VII → Track A/C (e0); D-IX-revoke → Track I (e0) |
| K10 | BLOCKED since E235: hosted compute (no scoped key), external benchmarks (no authorised access), external reviewer (none engaged) | same | Still BLOCKED in E236 |
| K11 | PBFT clusters: mr-03 quarantined after the seq-386,367 safety incident; mr-02 quarantined since 2026-11-15 | AGENTS.md | E236 does not use PBFT anchoring |
| K12 | Host load: load average ~27 on 8 vCPU during E236 (other sessions and services) | `uptime` 2026-11-25T00:37Z | Wall-clock figures in E236 are not performance claims |
