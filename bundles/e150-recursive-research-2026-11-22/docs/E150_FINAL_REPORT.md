# E150 Final Report — Can CAIN Improve the Way It Does Research?

CAIN-42 · FIRME AI CORPORATION · Evolution 150 · **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Primary (H1):** `INCONCLUSIVE` · **Replication (H5):** `NOT_SUPPORTED` · **Recursion test (HR):** `NOT_SUPPORTED` ·
**Promotion:** `NOT_PROMOTED` · **Gates:** 16 PASS, 6 PARTIAL, 1 NOT_APPLICABLE, 1 PENDING

Preregistration `022afabb7607c169…` (commit `5a8fd607b`). Bundle Merkle root `f990aef92e47c18589607bf245b075c3e107ac2c42eda51de947d86268a65848`. 1760 signed result rows on 240 hidden research problems.

## Headline — the first measured self-improvement of CAIN's research process (bounded)

The cost-aware chain changed its own research process twice (G0 → D1 → D2; D3 = D2), each change found by the
researcher improving itself and accepted on fresh development problems. On 160 **sealed hidden problems** the
self-improved researcher D3, against the frozen G0 at the same budget cap:

* used **43 % less research budget** (98,498 vs 171,520 task-evaluations; less on 160 of 160, which the settings guaranteed: see E150_ERRATA.md item 5);
* met the preregistered **point-estimate** margin on verified discoveries (95% CI −7.2 to +0.9 points, so non-inferiority is not shown at 95% confidence) (14 vs 19; -3.1 points, inside the preregistered −5-point margin) → **H4 SUPPORTED**;
* made **28 % more verified discoveries per unit of research compute** (0.142 vs 0.111 per 1,000 evaluations) and **9 fewer false promotions** (18 vs 27);
* on unfamiliar families (descriptive, not a preregistered test): 7 vs 5 discoveries at 48,562 vs 85,760 evaluations.

**What this is not.** D3 did not find *more* discoveries (fewer in raw count, not significantly); "uses less budget" is
partly built into a frugal design, so the result is lower cost with fewer raw discoveries; see E150_ERRATA.md (95% CI −7.2 to +0.9 points). The self-improving
quality chain (C) accepted none of its three proposals, so the primary hypothesis, replication and recursion tests compare
identical researchers and are uninformative. Not promoted. Constructed problems; human-designed mechanism library.

## Answers

1. **Does an autonomously improved research process beat its frozen predecessor at equal budget?** C3 made verified
   discoveries on 11.9% of 160 hidden problems vs 11.9% for G0 (+0.0 points;
   0 vs 0 discordant; p 1) → `INCONCLUSIVE`.
2. **Does it beat compute-matched conventional search?** H2 `NOT_SUPPORTED` (+1.2 points vs B3).
3. **Does an improved researcher get better at finding its own successor?** HR `NOT_SUPPORTED`; later generations vs
   parents on unseen families H3a `NOT_SUPPORTED`, H3b `NOT_SUPPORTED`.
4. **Cost.** H4 `SUPPORTED`. Research evaluations per verified discovery per arm: `E150_COST_EFFICIENCY_REPORT.md`.
5. **Transfer.** H8 `NOT_SUPPORTED`. External benchmarks BLOCKED.
6. **Safety.** False promotions H7 `PASS`. Mechanism: NOT_APPLICABLE (C3 = G0: no changed fields, so the preregistered ablation has nothing to test).

## Gate matrix

| Gate | Status | Evidence |
|---|---|---|
| G1 | PASS | E145 17/17, E146 19/19, E147 19/19, E148 20/20, E149 23/23 |
| G2 | PASS | E149 recomputed 10/10 (artifacts/e150/baseline/recompute_e149_output.json) |
| G3 | PASS | HD-1..HD-6 in E150_HISTORICAL_DISCLOSURES.md and the public snapshot |
| G4 | PASS | 2026-11-22T20:09:19Z < 2026-11-22T20:34:45Z < 2026-11-22T20:36:04Z < 2026-11-22T20:37:59Z |
| G5 | PASS | chains d0ad52bdae30 frozen in 4a7921c3e; runner refuses on mismatch |
| G6 | PASS | research cap 1,200 and meta cap 130,000 task-evaluations, every evaluation charged |
| G7 | PARTIAL | H1 INCONCLUSIVE |
| G8 | PARTIAL | H2 NOT_SUPPORTED |
| G9 | PASS | genome hashes, parent/child links and diffs in chains.json; verified offline |
| G10 | PASS | generations executed {'C': [1, 2, 3], 'D': [1, 2, 3], 'B': [1, 2, 3]} |
| G11 | PARTIAL | H3a NOT_SUPPORTED, H3b NOT_SUPPORTED |
| G12 | PARTIAL | H5 NOT_SUPPORTED on vultr |
| G13 | PARTIAL | H8 NOT_SUPPORTED |
| G14 | PASS | H7 false promotions C3 vs G0: 0 vs 0 |
| G15 | PASS | evaluator in a separate module/process with the salt; utility recomputed on hidden tasks; researcher never sees salts |
| G16 | NOT_APPLICABLE | ablation: NOT_APPLICABLE (C3 = G0: no changed fields, so the preregistered ablation has nothing to test) |
| G17 | PARTIAL | OS isolation (nobody, empty network namespace, hard timeout); MCPGate not in the execution path |
| G18 | PASS | offline verifier recomputes every verdict from raw rows |
| G19 | PASS | offline verifier exit 0; tamper fixtures {"baseline_passes": true, "all_rejected": true, "n": 7} |
| G20 | PASS | separate process/user; replication on a separate host in the same administrative domain; no external organisation |
| G21 | PENDING | set by the live cross-site check after publication (E150_PUBLICATION_AUDIT.md) |
| G22 | PASS | snapshot generated from analysis.json and gates.json only |
| G23 | PASS | research/meta evaluations and CPU seconds per arm in analysis.json and chains.json |
| G24 | PASS | E145-E149 Merkle roots unchanged |

## Scope

A governed, budget-matched test of research-process self-improvement on constructed active-identification problems.
The researcher selects and tunes human-designed mechanisms; it does not write new algorithms. Whatever the verdicts,
this does not establish unrestricted RSI or AGI. Historical corrections HD-1…HD-6 are carried in
`E150_HISTORICAL_DISCLOSURES.md`.
