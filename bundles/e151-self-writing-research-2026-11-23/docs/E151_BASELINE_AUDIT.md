# E151 Baseline Audit — independent forensic check of E150

CAIN-42 · FIRME AI CORPORATION · Evolution 151 (Part I) · **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

Audited 2026-11-22 by a separate session from the one that built E150. Historical bundles were read, never edited.

## Immutable references (resolved from repository history, not assumed)

| Item | Value | How it was checked |
|---|---|---|
| E150 preregistration hash | `022afabb7607c1695265702f190a7738ad8d1bd91cb57412b16c28253a9d9e0d` | recomputed from `artifacts/e150/preregistration.json` (canonical JSON minus the hash field) |
| E150 preregistration commit | `5a8fd607b` (2026-11-22T20:07:57Z) | `git log` |
| E150 freeze commit | `4a7921c3e` (chains frozen before confirmation) | `git log` |
| E150 aborted first launch | `429ed6aba` (HD-7, 0 result rows) | `git log`, `artifacts/e150/aborted_runs/attempt1/` |
| E150 final commit | `e0a885ec7661125649deff35ad708d59d464a35d` (2026-11-22T22:35:54Z) | `git log` |
| Pointer branch | `evolution-150` → `e0a885ec7` (same commit) | `git log -1 evolution-150` |
| E150 Merkle root | `f990aef92e47c18589607bf245b075c3e107ac2c42eda51de947d86268a65848` | recomputed from `MANIFEST.json` file list; every listed file re-hashed from disk and matched |

## Verification performed

1. **E150's own offline verifier:** `python3 -I artifacts/e150/verify_e150_offline.py artifacts/e150` → **24/24 checks passed** (includes Ed25519 signatures on all 1,760 primary rows and 96 replication rows, salt commitments, tamper fixtures).
2. **Independent recomputation** (`scripts/evolution151/recompute_e150.py`, standard library only, imports no CAIN code; output `artifacts/e151/baseline/recompute_e150.json`):
   * preregistration hash recomputes ✓; manifest files match disk ✓; Merkle root recomputes ✓; row files bound to their run records ✓;
   * every preregistered verdict recomputed from raw rows with exact one-sided McNemar tests and Holm correction, and matches the bundle's `analysis.json` ✓.

| Test | Comparison | Discordant (a-only / b-only) | Rate diff | p | Verdict (bundle = recomputed) |
|---|---|---|---|---|---|
| H1 | C3 vs G0, 160 bool problems | 0 / 0 | 0.000 | 1.0 | INCONCLUSIVE |
| H5 | C3 vs G0, 48 replication problems (separate host) | 0 / 0 | 0.000 | 1.0 | NOT_SUPPORTED |
| H2 | C3 vs B3 | 7 / 5 | +0.0125 | Holm 1.0 | NOT_SUPPORTED |
| H3a | C2 vs C1 (unfamiliar families) | 0 / 0 | 0.000 | Holm 1.0 | NOT_SUPPORTED |
| H3b | C3 vs C2 (unfamiliar families) | 0 / 0 | 0.000 | Holm 1.0 | NOT_SUPPORTED |
| H8 | C3 vs G0 (unfamiliar families) | 0 / 0 | 0.000 | Holm 1.0 | NOT_SUPPORTED |
| H4 | D3 vs G0: budget | D3 cheaper on 160/160 problems | 98,498 vs 171,520 evals | Holm 4.1e-48 | SUPPORTED |
| H4 | D3 vs G0: discoveries | 3 / 8 | −0.031 | 0.967 (D3 better) | non-inferior within −5 pt margin |

## The 15 mandatory findings (all confirmed from raw data)

| # | Finding | Status |
|---|---|---|
| 1 | E150 primary H1 was INCONCLUSIVE | ✓ confirmed |
| 2 | C3 was identical to G0 (same genome hash `52c614ef…`, empty diffs) | ✓ |
| 3 | C1, C2, C3 were all rejected (CONFIRMATION_REJECTED) | ✓ |
| 4 | Fresh replication H5 was NOT_SUPPORTED | ✓ |
| 5 | D1 and D2 were accepted cost-aware research-process changes | ✓ |
| 6 | D3 was rejected as a further modification (D3 hash = D2 hash) | ✓ |
| 7 | D3 used ≈43 % less research budget (42.6 %: 98,498 vs 171,520) | ✓ |
| 8 | D3 had 14 discoveries vs G0's 19 | ✓ |
| 9 | D3's efficiency gain is **not** more absolute discovery (fewer in raw count; p 0.967 for "D3 better") | ✓ |
| 10 | B3 was accepted through conventional random genome search | ✓ |
| 11 | H2, H3a, H3b and H8 were NOT_SUPPORTED | ✓ |
| 12 | External benchmarks remained BLOCKED | ✓ |
| 13 | E150's researcher composed and tuned human-designed mechanisms (15 numeric genes); it wrote no code | ✓ (`mechanisms_not_in_scope.new_algorithms` in the preregistration) |
| 14 | MCPGate was not in the E150 execution path (G17 PARTIAL: OS isolation only) | ✓ |
| 15 | Cross-site publication parity | see `E151_PUBLIC_SURFACE_AUDIT.md` — E150 content itself was correct everywhere; two shared feeds lagged and were fixed |

E150's original **NOT_PROMOTED** verdict is preserved. Every historical disclosure (HD-1 … HD-7) is carried forward unchanged.

## E150 variance and pairing structure (input to the E151 power analysis)

* G0 discovery rate on bool problems: **11.9 %** (19/160); dev pilot estimate had been 15.6 %.
* Outcomes are strongly paired within problem: two genuinely different researchers disagreed on only **6.9 %** (D3 vs G0) and **7.5 %** (B3 vs G0) of problems.
* Family heterogeneity is large: G0 rate 11.9 % (bool), 0 % (bool_F4), 15.6 % (thr). Unfamiliar-family tests need per-family stratification.
* E150's preregistered power: 27 % for +5 pt, 65 % for +10 pt (n = 160, independence assumed). The paired structure above makes a powered design feasible: see `E151_RESEARCH_PLAN.md` § Power.

## Scope note

This audit establishes that E150's numbers are what the bundle says. It does not add independence beyond a second session on the same host and administrative domain; no outside reviewer has run the kit.
