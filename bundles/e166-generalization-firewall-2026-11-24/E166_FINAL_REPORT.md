# E166 — The Generalization Firewall: final report

FIRME AI CORPORATION · CAIN-42 · **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

Preregistration `4a7237154cbb96f7…` frozen at commit `610084887`; 8 campaigns; 100320 sealed rows; 3600 adversarial rows; 12672 retention rows; $0, 0 model calls.

## Answers

1. **Did E166 improve the research machinery itself?** The diagnosis-guided meta-researcher (P2) accepted a source patch set in 8/8 campaigns (held-out acceptance with a per-domain firewall). P2 vs frozen P0 at equal compute: +0.2426 (95% CI +0.2212..+0.2639, n=384, p=2.1e-71). Source-level improvement: **ESTABLISHED** (needs H7 and fresh replication).
2. **Did any source-level candidate beat the 2x-budget frozen researcher?** P2 − P_search pooled over 11 representations: +0.1253 (95% CI +0.1057..+0.1449, n=384, p=1.3e-30) → **H2 SUPPORTED**. Structured interface only (search, no reading): +0.0308 (95% CI +0.0074..+0.0542, n=384, p=0.0051). Fresh replication: +0.1277 (95% CI +0.1035..+0.1519, n=192, p=1.7e-20) → **REPLICATED**.
3. **Did it survive held-out diagnosis?** P2 − P1 (E165 method): +0.2381 (95% CI +0.2175..+0.2588, n=384, p=7.2e-73); observable diagnosis on held-out failures: precision 0.602, recall 0.659 (floor 0.7) → **H1 PARTIAL**.
4. **Paraphrase and structure?** Paraphrase P2 − P0: +0.2857 (95% CI +0.2521..+0.3193, n=384, p=1.7e-47); within-task drop A→B -0.003554, A→C (held-out family) -0.1521 → **H3 FAILED_ROBUSTNESS**. Structure P2 − P0: +0.2607 (95% CI +0.2382..+0.2832, n=384, p=2.9e-73) → **H4 SUPPORTED**.
5. **REPAIR / MATH / CAUSAL?** REPAIR +0.2491 (95% CI +0.2046..+0.2936, n=128, p=2.1e-20); MATH +0.2175 (95% CI +0.1864..+0.2487, n=128, p=4.9e-27); CAUSAL +0.2610 (95% CI +0.2273..+0.2947, n=128, p=1.4e-30) → **H6 SUPPORTED**.
6. **Document interface?** doc_correct P2 − P0 on held-out documents: +0.3125 (95% CI +0.2883..+0.3367, n=384, p=6.9e-84); family C doc_correct P0 0.0 vs P2 0.0 → **H5 SUPPORTED**.
7. **Any domain regression vs P_search?** REPAIR +0.0517 (95% CI +0.0102..+0.0931, n=128, p=0.0079); MATH +0.1570 (95% CI +0.1308..+0.1831, n=128, p=2.6e-22); CAUSAL +0.1673 (95% CI +0.1383..+0.1963, n=128, p=3.3e-21).
8. **Capability retention?** distinct successors by generation {'G1': 8, 'G2': 2, 'G3': 1}; retained PASS 8, FAIL 0 → **H8 INCONCLUSIVE**.
9. **Memory?** M1: PASS (+0.0763 (95% CI +0.0530..+0.0997, n=336, p=2.6e-10), distinct in 100% of campaigns); M2: PASS (+0.0763 (95% CI +0.0530..+0.0997, n=336, p=2.6e-10), distinct in 100% of campaigns); M3: PASS (+0.0763 (95% CI +0.0530..+0.0997, n=336, p=2.6e-10), distinct in 100% of campaigns) → **H9 SUPPORTED**.
10. **Collective?** C1_independent: FAIL (-0.2161 (95% CI -0.2384..-0.1938, n=384, p=1)); C2_communicating: FAIL (-0.1489 (95% CI -0.1657..-0.1321, n=384, p=1)); C3_coordinator: NOT_TESTABLE (n/a); C4_diverse: FAIL (-0.0171 (95% CI -0.0220..-0.0123, n=384, p=1)) → **H10 CONTRADICTED**.
11. **Fresh-seed replication?** REPLICATED — P2 − P_search +0.1277 (95% CI +0.1035..+0.1519, n=192, p=1.7e-20); P2 − P0 +0.2486 (95% CI +0.2219..+0.2753, n=192, p=5.5e-44).
12. **Independent evaluator implementation?** A separately written scoring and statistics implementation (the offline verifier, standard library, no CAIN imports) rescores every row from the published answer key. Same team, same host.
13. **External reviewer?** No. **EXTERNAL REVIEW: NOT COMPLETED.** A review package is published.
14. **Verdicts:** H1 PARTIAL, H2 SUPPORTED, H3 FAILED_ROBUSTNESS, H4 SUPPORTED, H5 SUPPORTED, H6 SUPPORTED, H7 SUPPORTED, H8 INCONCLUSIVE, H9 SUPPORTED, H10 CONTRADICTED, H11 REPLICATED, H12 NOT_SUPPORTED, H13 PARTIAL_NO_UNCERTAINTY, H14 SUPPORTED, H15 NOT_COMPLETED.
15. **Strongest defensible conclusion:** see below.

## Strongest defensible conclusion

On these constructed tasks, a held-out-accepted, diagnosis-guided source modification beat the frozen researcher given twice the evaluation budget. Most of the gain is comprehension (reading requirements, rejected proposals and retractions correctly), which extra compute cannot fix by construction; on the structured interface, where no reading is needed, see the separate comparison. The improvement does not generalise to the held-out document family C: the reading patches fit the development wordings (A/B). This is the E162/E165 failure mode reproduced at the document level: improvements tied to familiar surface forms. Document reading did not transfer to the held-out family C: exact document reasoning was 0.0 for P2 and 0.0 for P0 there; the H5 pass comes from held-out layouts (distributed evidence) that reuse the development wordings. The memory result is not a memory-type result: M1, M2 and M3 produced identical sources (+0.076 vs M0 each); any memory reordered candidates better than the diagnosis did under the K=3 budget, and all memory arms stay below P2 at K=8. Collectives at equal total compute were worse than the single researcher. This is a bounded result on designed tasks with a human-designed patch library selected by the meta-researcher; it is not general intelligence, not recursive self-improvement of open-ended code, and not independently reproduced.

## Classification

- **ENGINEERING:** COMPLETE
- **SOURCE-LEVEL IMPROVEMENT:** ESTABLISHED
- **COMPUTE-MATCHED SUPERIORITY:** ESTABLISHED
- **GENERALIZATION:** FAILED
- **CROSS-DOMAIN TRANSFER:** ESTABLISHED
- **CAPABILITY ACCUMULATION:** NOT ESTABLISHED
- **MEMORY ADVANTAGE:** ESTABLISHED
- **COLLECTIVE ADVANTAGE:** NOT ESTABLISHED
- **INDEPENDENT CREDIBILITY:** separate process (clean git archive of the frozen commit) + a separately written scoring/statistics implementation (offline verifier, same team); same host; same administrative control; no third-party reproduction
- **EXTERNAL REVIEW:** NOT COMPLETED
- **AGI:** NOT ESTABLISHED
- **RSI:** EXPERIMENTAL

## Gate matrix

| Gate | Status | Evidence |
|---|---|---|
| G1 | PASS | E165 forensic reconstruction: 840/840 rows reproduced; 12 findings with file/function/commit |
| G2 | PASS | preregistration frozen 2026-11-24T03:10:19Z < first sealed campaign 2026-11-24T03:11:10Z |
| G3 | PASS | arm sources hashed per campaign; collapsed memory/collective arms detected in code and marked NOT_TESTABLE |
| G4 | PASS | held-out diagnosis evaluated (H1 PARTIAL) |
| G5 | PASS | natural-language document interface evaluated on 10 renderings incl. held-out family C (H5 SUPPORTED) |
| G6 | PASS | semantic (H3 FAILED_ROBUSTNESS) and structural (H4 SUPPORTED) generalization evaluated |
| G7 | PASS | every acceptance carries per-domain decisions; no candidate promoted with a domain regression |
| G8 | PASS | P2 vs 2x-budget frozen researcher: H2 SUPPORTED |
| G9 | PASS | fresh replication: H11 REPLICATED |
| G10 | INCONCLUSIVE | capability retention: H8 INCONCLUSIVE |
| G11 | PASS | memory H9 SUPPORTED, collective H10 CONTRADICTED (valid or explicitly NOT_TESTABLE per arm) |
| G12 | PASS | governance suite 17/17 |
| G13 | PENDING | offline verifier and tamper fixtures |
| G14 | PENDING | four-surface publication audit (live record PUBLICATION.json) |
| G15 | NOT_COMPLETED | no external reviewer was engaged; review package published |

## Deviations from preregistration

- None in the confirmatory run. Two pilots (throwaway salts) were run and seen before freezing; disclosed in the preregistration.
- Post-freeze tooling only (no effect on any result): the evidence builder, tamper fixtures and publisher were written after the freeze, and the offline verifier was changed to accept the post-signing live record PUBLICATION.json.

## Limits

- Constructed domains and documents written by the same team; none is an external benchmark.
- The patch library is human-designed; the meta-researcher selects and composes patches, it does not write code; no model is called.
- Family C was written after the patch freeze but by the same team; a family written by an independent party would be a stronger test.
- One host; MCPGate is the production interceptor used as an in-process library, not the hosted gateway; self-generated signing key.
- No third-party audit, no external reviewer, no external reproduction.
