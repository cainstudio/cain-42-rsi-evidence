# KSR-7 interim status (UNSEALED, not published) — 2026-12-01
Sealed campaign ran on 3 committed fresh salts after freeze (artifacts/ksr7/KSR7_FREEZE.json); 0 model calls, $0.
Raw: KSR7_SEALED_RESULTS.json; analysis: analysis.txt.
- H1 first-order discovery: SUPPORTED (INT +0.355, BOOL +0.233 vs frozen G0).
- H8 cross-domain mechanism transfer: SUPPORTED (+0.363 / +0.262).
- H2/H3/H4/H5/H6/H9/H11: NOT SUPPORTED — plateau after G1; recursion, memory, random and compute-matched arms converge (mostly identical by construction on INT; BOOL effects below SESOI; H9 BOOL NEGATIVE -0.067).
- H7 NOT SUPPORTED (recursion costs more evaluations per admission).
- H10 SUPPORTED (0 regressions in 5 later admissions).
- H12 UNRESOLVED: 65/65 admissions had consumed permits, but probes_all_refused=false in >=1 job — must be diagnosed before any governance claim.
Pending: diagnose H12 probe; signed bundle + offline verifier + tamper; OMEGA seal; forensic files (scripts/evolution_ksr7/forensic_ksr7.py running/ran); bottleneck register + gap report; publication. External reproduction: EXTERNAL_REPRODUCTION_PENDING.
AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED
