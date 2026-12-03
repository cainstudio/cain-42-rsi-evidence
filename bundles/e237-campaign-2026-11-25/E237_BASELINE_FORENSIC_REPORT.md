# E237 — Baseline forensic report (inheritance audit)

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

Audit window: 2026-11-25T00:20Z–00:55Z. Branch `evolution-79`. E237 parent commit `d9ac85e84`; E237 freeze commit `12bfa1a18`.

## 1. Repository state at audit

- Working tree: large pre-existing modification set from earlier sessions (site generators, ledgers, snapshots). E237 touched only its claimed paths (`EVOLUTION237_COORDINATION.md`, `cain/cain2027/e237/**`, `scripts/evolution237/**`, `tests/test_e237.py`, `artifacts/e237/**`, `docs/evolution/E237_*.md`).
- Concurrent sessions: E236 is owned by two other Claude sessions (e0 and c8). **E237 did not read, edit, stash or revert E236 paths beyond inspection.**

## 2. E236 status (the immediate parent campaign)

| Item | State at audit |
|---|---|
| Coordination | `EVOLUTION236_COORDINATION.md`; e0 owns Phase 0, Track A/C retention, Track I governance, final bundle; c8 owns Track B/D/E transfer, RSI, lineage |
| Preregistration | **PART1 frozen** `2026-11-25T00:34:25Z`, parent `ffefb703d`; c8 tracks B/B2/D/E + governance |
| Engine files | `retention.py`, `transfer.py`, `lineage.py`, `governance.py`, `transfer_run.py`, `transfer_verify.py`, `fastsolve.py` |
| Sealed result | **None yet.** No final bundle, no OMEGA seal, no public claim |
| Remaining | e0 Track A/C run + Track I + merge of `PREREG_PARTS/*.json` + the single freeze + run + bundle + seal + publication |

**E237 conclusion:** E236 is **in flight, not complete**. E237 does not claim any E236 result, does not publish one, and does not silently skip it. E237 is a separate, fully preregistered evolution that answers a different question (runtime durability and governance).

## 3. Inherited scientific record (read-only)

| Evolution | Verdict | Evidence used by E237 |
|---|---|---|
| E231 | method transfer, constructed | context 59/90 vs raw 37/90 (three domains) |
| E232 | content transfer, shared concepts | 13/40 vs 1/40 random; depth-4 compute arm NOT_SUPPORTED; G7 learning mechanism FAIL; G8 recursive improvement FAIL |
| E233 | forensic audit, no new capability | 12-system integrated organism **ABSENT**; capability matrix |
| E234 | governed non-identity transfer | NOT_SUPPORTED (aligned 4/40) |
| E235 | coverage-matched non-identity | NOT_SUPPORTED (coverage 5/6 on replication; aligned 20/40 both salts; target-only 0/20) |
| E201 | program-disjoint compounding | PARTIAL_TWO_STEPS; G1 26/0, G2 24/0; depth-4 **wins** 24 vs 14 |
| E202 | equal-search library | SUPPORTED; final l4 105 vs depth-4 61 |
| E203 | new-family replication | NOT_SUPPORTED (final advantage 75 vs 52; H2 second step 0/0) |
| E184/E185 | RSI compounding audit | strict 6 → 14 → 28 on 65 distinct tasks; G3/G4 do not hold |
| E172 | self-improved research process | +0.0672 (40 campaigns), replicated +0.0773 |
| E165/E167/E168 | self-modification attempts | E165 source patch hurt sealed performance; E167 wrote nothing accepted; E168 reader +0.2167 but reader RSI NOT_ESTABLISHED |
| E157 | governed research organism | capability +0.0477; RSI **negative**; memory negative; public-data gain did not transfer |
| E109 | open-world causal discovery | 44/52 vs random 43/52: no selection advantage |
| E79/E110 | collective intelligence | model-backed 3.5× baseline; **no collaboration quality gain**; speed 2.1–3.8× |
| E144 | autonomous research | confirmatory underpowered; O4 **retracted**; O5 collective negative |
| E129/E135 | bounded RSI | E135 tier-8 5/6; tiers 12/16 unsolved |

## 4. Inherited infrastructure

- **Governance:** `cain/mcp_proxy.MCPTransparentInterceptor` (default-deny, production); `GovernedRunner` pattern (E234) reused by E235; OMEGA SEAL issue/verify/redeem; 64 published bundles, 63 ALLOWED, 1 NO (E148, source withdrawn).
- **Evidence:** signed bundles, Merkle roots, standalone verifiers, tamper suites, a 15/15 clean-copy replication kit.
- **Persistence:** AETHER-33 (SQLite, single process), workforce queues (SQLite, leases), E141 engine (SQLite durable mission state). **No organism-wide crash-safe exactly-once effect store existed.** E237 built one.
- **Limits:** one host, no host-reboot drill, no concurrent organism fleet, hosted gateway is a preflight not the execution path, external benchmarks/review blocked, no third-party audit.

## 5. Regression check performed

- `python3 -m pytest tests/test_e237.py -q` → **7 passed**.
- Core bundle verifier → **37/37**; tamper suite → **9/9 rejected** (control passes).
- Published replication kit → **15/15 PASS** (before E237; E237 adds a 16th entry after publication).

## 6. What E237 changes in the inheritance

- Adds a durable, crash-safe, exactly-once effect store with an append-only SHA-256 chain and an independent fence.
- Adds a per-episode governed permit path bound to the episode id and parameter hash.
- Adds a 23-case adversarial/concurrency lab with an honest NOT_IMPLEMENTED finding (permit revocation).
- Does **not** change any prior evidence, claim, seal or E236 file.

## 7. Unfinished inheritance items

- E236 final run, bundle, seal and publication (other sessions).
- E236 Track A/C retention measurement and the DGM-style archive comparison.
- Host-reboot/power-loss recovery; concurrent organism workers; hosted execution path; integration contract for the twelve subsystems; external benchmark; external reviewer.
