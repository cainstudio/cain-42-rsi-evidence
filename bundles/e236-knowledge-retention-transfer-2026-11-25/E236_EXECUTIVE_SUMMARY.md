# E236 — Executive summary

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

E236 was run by two Claude sessions, e0 and c8 (claims in `EVOLUTION236_COORDINATION.md`), on parent `ffefb703d` (E235 published, OMEGA-000000169). There were two preregistration freezes, PART1 `336f0ba46` (c8 tracks) and PART2 `31f34504b` (e0 tracks), and every sealed task was generated after its part's freeze. Total: 0 model calls, $0, one host.

## Results
| Track | Preregistered verdict |
|---|---|
| A/C continual learning + retention (e0) | **CONTINUAL_RETENTION_NOT_SUPPORTED**: memory beats no memory and knowledge beats compute, but the store does **not** beat naive accumulation, and forgetting was 5.9% (> 5%) on the main salt |
| H restart persistence (e0) | SUPPORTED: fresh-process reload reproduces results exactly on both salt sets |
| I governance (e0) | SUPPORTED: 17/17 cases; cross-process KILL race, 0 effects after the fence |
| B cross-domain transfer (c8) | **TRANSFER_SUPPORTED**: H-B1 55 vs 2, H-B2 55 vs 0, H-B3 53 vs 3; 6/6 functional coverage on 3/3 salts (fixes E235's 5/6) |
| B2/C learning-procedure transfer (c8) | **TARGET_LEARNING_SUPPORTED** (H-B5 57 vs 0); CONTENT_ADDS_TO_LEARNING (H-B6 57 vs 8) |
| D/E multi-generation RSI (c8) | **ARCHIVE_BEATS_GREEDY = false** (H-D1 27 vs 16, not significant); greedy saturates by G4 (H-E1 null); the archive catches up to the same plateau (H-E2 22 vs 3) |

## What changed in the organism
- An evidence-gated **knowledge store** with provenance, protected capabilities, an itemwise regression gate and a hash-chained journal, which reloads identically after a restart.
- A prefix-caching solver identical to E201's search and about 4× faster.
- Revocation, KILL fence and resource budget enforced inside the same ledger transaction as the effect. The third-session E237 had disclosed "permit revocation NOT_IMPLEMENTED"; E236 implements and tests it.
- Guaranteed-coverage transfer and a target-side learner (c8).

## What did not happen
No compounding RSI: improvement saturates at the dev-set ceiling. Consolidation does not beat simply keeping everything. Transferred content **interferes** with learning new target concepts (post-hoc: −8/+0 on target-only tasks). No external benchmark, reviewer or model.

Verification: e0 verifier 35/35 + c8 verifier 42/42 from the bundle; tamper 11/11 rejected.
