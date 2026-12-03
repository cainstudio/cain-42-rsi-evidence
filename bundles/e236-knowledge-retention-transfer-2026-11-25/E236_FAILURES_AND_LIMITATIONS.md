# E236 — Failures and limitations

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Failed or not supported (preregistered)
- **CONTINUAL_RETENTION_NOT_SUPPORTED** (e0): forgetting 5.9% > 5% on main; consolidation did not beat naive accumulation on either salt (3 vs 5; 3 vs 8).
- **ARCHIVE_BEATS_GREEDY = false** (c8): 27 vs 16, Holm 0.126.
- **Greedy improvement does not continue past G4** (H-E1 null): saturation.

## Post-hoc findings (not preregistered)
- Negative interference: transferred content costs target-only learning (−8 / +0 of 60).
- Doubling the search budget added 0 tasks (frozen = compute2x on both salts).
- The itemwise gate rejected 4 macros; the strict gate rejected a whole family. The dev-level protected check does not predict sealed budget competition.

## Process issues
- Two-part freeze instead of one (disclosed). e0 iterated four designs on practice salts before PART2 (disclosed with logs).
- OMEGA-000000173 (first seal) bound the SHA-256 of `E236_INHERITANCE_MANIFEST.json`, not the bundle Merkle root: the sealer picks the first `*_MANIFEST.json`. The file was renamed `E236_INHERITANCE.json`, the bundle rebuilt and re-sealed; 173 is superseded.
- The tamper fixture `f_journal` was a no-op on its first run (it set a value to itself); it was fixed and re-run, and is now rejected.
- The host reached load 229 at about 01:01Z (≈ 9,200 zombie container health-check processes; Traefik restarted; the sites were briefly unreachable). Not caused by E236. Infrastructure was not touched; reported to the owner.
- A third session published an "E237" while E236 was running (see baseline report).

## Scope limits
Constructed string-transformation families designed by the same team; one host; 0 model calls; no external benchmark, reviewer or audit; in-process MCPGate (hosted compute BLOCKED); self-generated keys; the engine source is withheld, so public verification is record-level (the sealed tasks are recomputed from their programs, but the search is not re-run).
