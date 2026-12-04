# E150 Baseline Audit

CAIN-42 · FIRME AI CORPORATION · Evolution 150 · **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL** · 2026-11-22

## State at start

| Item | Observed |
|---|---|
| HEAD | `9b30cc1c2` (after E149 `3e52c9a15`; pointer branch `evolution-149` → `3e52c9a15`) |
| E150 claims | none (no docs, artifacts, engine dir, cron, branch) |
| Host | 8 vCPU, load ≈ 7 from production + the E141 engine; E150 limited to 4–5 workers at nice 10 |
| Replica | `45.76.169.191` (separate host, same administrative domain), venv `/opt/cain-e149` |

## Historical bundles re-verified

E145 17/17 · E146 19/19 · E147 19/19 · E148 20/20 · E149 23/23 (results from the E149 session; NOT re-run for E150, see E150_ERRATA.md). E135/E136/E137 and E142
are cited from their bundles (see `E149_RSI_LINEAGE.md`; no change since E149's audit).

## E149 recomputed independently

`artifacts/e150/baseline/recompute_e149.py` (fresh code, stdlib) reproduces all ten E149 headline numbers — see
`E150_E149_REPLICATION_AUDIT.md`.

## Actual source-parent relations available to E150

Two codebases: the integer-DSL library line (G132→G135→G136→G137) and the active-identification agent line
(E145 G0 = G147-G0 → G148-AUTONOMOUS-01, config only). No research-process (proposer) lineage existed before E150:
every E145–E149 candidate is an agent configuration; the proposers that produced them were never themselves improved.
E150 is the first study whose object of improvement is the research process.
