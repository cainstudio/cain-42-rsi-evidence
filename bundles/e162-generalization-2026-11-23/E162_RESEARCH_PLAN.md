# E162 Research Plan — The Generalization Breakthrough Superorganism

PLANNING DOCUMENT (no results). AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL.

## Starting point (Phase 1, done)
`FORENSIC_BASELINE.md`: E161 re-verified offline (PASS). Its unseen-domain transfer FAILED (H6 -0.042, p 0.865) and
did not replicate (H7 -0.036, p 0.841). CLADDER's E161 increment is not significant (+0.12 pts, p 0.19); ARC is
15/400 and 0/120 on public splits. H8 is reclassified as engineering. Nine public statements are flagged.

## Central question
Can CAIN-42 produce self-improvements that transfer to domains the improver never saw, and can the process that
produces them improve across generations?

## Working hypothesis for the failure (to be tested, not assumed)
E159's champion was *selected* by its average score on the pooled four-domain development mixture. Selection on a
pooled score rewards whatever helps the easiest-to-improve domains, including domain-specific budget schedules, and
nothing in the loop penalises a loss on an unseen structure. If that is the cause, changing the selection rule
(worst-domain / leave-one-domain-out) should produce candidates that transfer, without changing the proposer.

## Phases
1. **Forensic audit** — done (`scripts/evolution162/forensic.py`).
2. **Design + preregistration** — `E162_HYPOTHESIS_PREREGISTRATION.json`, frozen by SHA-256 in git before any
   candidate or salt exists.
3. **Generalization engine** — domain characterisation (noise, ruggedness, top-gap, dimensionality) for the 4
   development and 5 protected families (`domain_distance_report.json`); shortcut analysis of G2_e159's procedure
   on packing (`shortcut_analysis.json`); the three new protected families (needle, heavytail, highdim) are written
   now, before candidates; the five selection rules (pool, lodo, robust, shift) run on the same candidate pool.
4. **Improver engine** — proposer as subject: frozen P0, mutation P1, failure-analysis P3, search P7, hybrid P9 at
   matched proposal budget; P0→P5 lineage where each generation sets its successor's proposal settings; measure
   verified improvements per 1000 evaluations (H3, H4, H13). $0 external API (owner default).
5. **Collective** — H5 is designed only after E155's sealed result (it tests the same question).
6. **Memory** — operator-success memory from E162 development only; memory vs no-memory; non-inferiority on the
   development domains (H7, H8).
7. **Independent evaluation** — protected evaluator process holds target generators and salts; reproduction kit
   (specs, hashes, commands, analysis code) for an outside party; H12 stays NOT COMPLETED unless one happens.
8. **Governance** — every evaluation runs through MCPGate + bwrap; every E162 action and the final bundle carry
   OMEGA SEALs; kill switch and recovery tests (H15).
9. **Scientific review** — classify every hypothesis; publish negatives.
10. **Publication** — signed bundle, `verify_e162_offline.py`, four surfaces, sealed by OMEGA SEAL.
11. **Final verification** — offline verifier, tamper suite, parity audit.

## Compute
The host is shared with E155/E153 (load ~48 on 8 cores at planning time). Compute phases (3-8) start after E155 and
E153 finish, with max 2 workers, nice 15, 4 GB, 6 h per campaign, $0 API. Budgets are preregistered and enforced.

## What would count
- Transfer: H1+H2 SUPPORTED on protected families with replication.
- Improving the improver: H3+H4 SUPPORTED; otherwise the record says "ordinary iterative improvement".
- If neither, E162 publishes exactly where and why it failed.
