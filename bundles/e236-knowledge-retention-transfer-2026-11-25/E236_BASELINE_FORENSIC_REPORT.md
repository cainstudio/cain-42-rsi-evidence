# E236 — Baseline forensic report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

- Branch `evolution-79`, parent `ffefb703d96ee7dec92fa34a186521d05fe92c39` (E235 claim + history chapter).
- **E235 was FINISHED, verdict NOT_SUPPORTED, OMEGA-000000169 ALLOWED.** This session re-ran its standalone verifier from a clean copy: **38/38 PASS**.
- Estate re-verification (peer session c8, `artifacts/agi-rsi-audit/VERIFIER_RERUN.json`): 62 OMEGA-sealed bundles each re-verified in an empty directory, **61/62 pass**. e165 (OMEGA-000000101) fails because its candidate diffs were withdrawn after sealing.
- Claim-vs-data model audit (c8, claude-opus-5-5, owner-funded): 24 MATCH, 26 PARTIAL, 1 MISMATCH (e154 phase 1), the rest not checkable or with no public claim. These are leads, not verifier results.
- Untested E235 items carried forward: D-V multi-generation RSI → Track D/E; D-VI-B learning-procedure transfer → H-B5/B6; D-VII retention suite → Track A/C; D-IX-revoke → Track I. Still BLOCKED: hosted compute, external benchmarks, external reviewer.
- Full list: `E236_KNOWN_FAILURES.md`; machine-readable: `E236_INHERITANCE.json`.
- **Out-of-order E237 (recorded, not changed):** while E236 was running, a third session (not e0, not c8) preregistered, sealed (OMEGA-000000170/171) and published an "E237 persistent governed organism" (commits `d9ac85e84`…`cbc2ba82d`). The owner's E237 directive said to finish E236 first. Our follow-on work is therefore numbered **E238**.
