# E231 — Open-world transfer: the E205 string method on the E186 integer-tuple domain

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict: TRANSFER_SUPPORTED.** The development-only macro-learning *method* learned on constructed string families, applied unchanged to a structurally different integer-tuple domain, solved 59 of 90 sealed tasks against 37 of 90 for a depth-4 primitive search at the same 24,000-candidate budget (exact McNemar +22/−0, Holm p = 4.8×10⁻⁷), and 54 of 90 when seeded with 16 random macros (context vs raw +5/−0, Holm p = 0.03125). The 48,000-candidate primitive control also solved 37 of 90.

## What was transferred

This is **method transfer, not content transfer**. The macros used in the target domain were learned from the target domain's own development tasks. Nothing learned on strings was carried into the integer solver except the procedure: build a development-only macro library from solved tasks, promote only when development performance improves with retention, and search the augmented library at a fixed candidate budget. The result therefore says the procedure generalises across a structural boundary; it does not say string knowledge helps integer problems.

## Design

| item | value |
|---|---|
| source | E202/E205 dev-only macro-library method (string families) |
| target | E186 integer-tuple hierarchy, 12 primitives, vectors of length 5 |
| domains | 3, fresh salts committed before the run |
| development / sealed | 30 / 30 per domain |
| sealed evidence | 3 examples + 7 held-out inputs per task |
| promotion | development only; accept iff development improves and generation-0 development solutions are retained |
| generations | 4 |
| search | E186 depth-first solver, max depth 4 library entries, 24,000 candidates |
| scratch | primitives only, depth 4, 24,000 candidates |
| compute control | primitives only, depth 4, 48,000 candidates |
| models / spend | 0 model calls, $0.00 |

## Results

| arm | sealed solved (of 90) |
|---|---|
| context (method, learned macro library) | **59** |
| raw (method seeded with 16 random macros) | 54 |
| scratch (primitive depth-4, 24k) | 37 |
| compute (primitive depth-4, 48k) | 37 |

| hypothesis | contrast | statistic | verdict |
|---|---|---|---|
| H1 | context vs raw | +5/−0, p = 0.03125, Holm 0.03125 | SUPPORTED (small discordant count) |
| H2 | context vs scratch | +22/−0, p = 2.38×10⁻⁷, Holm 4.77×10⁻⁷ | SUPPORTED |
| H11 | negative transfer vs scratch | 0 context losses | SUPPORTED |
| exploratory | context vs 48k compute | +22/−0, p = 2.38×10⁻⁷ | SUPPORTED |

Per domain (context / raw / scratch / compute, of 30): d0 18/18/12/12; d1 23/18/13/13; d2 18/18/12/12.

## What this does and does not show

1. **Demonstrated:** a development-only library-learning procedure, developed on string families, improves sealed performance on a structurally different integer-vector domain under a fixed candidate budget, and does not cause negative transfer there.
2. **Not demonstrated:** transfer of learned *content*. No string macro was reused on integers.
3. **Not matched:** candidate budget and library-entry depth are matched (24,000; depth 4), but a macro composes up to 6 primitives, so the method reaches deeper primitive compositions than the depth-4 scratch arm. The 48,000-candidate scratch control removes a simple budget explanation but not a depth explanation.
4. **Selection effect:** starting with *any* macro library already lifts performance (raw 54 vs scratch 37). The incremental value of selective learned memory over random memory is 5 tasks with 5 discordant pairs (p = 0.03125); it is real under the rule but small and should not be over-read.
5. **No AGI or RSI claim.** This is one constructed transfer test, three domains, one seed set, same team, no external reviewer.

## Integrity

- Preregistration frozen 2026-11-24T19:24:05Z; salt commitments verified before reveal.
- **DEVIATION-1:** the preregistered engine sketch passed primitive indices to the E186 solver, which requires a library of index sequences. The implementation was corrected after the freeze. Hypotheses, arms, budgets, salt commitments and promotion rule were unchanged; both the preregistered and executed engine SHA-256 are recorded.
- Salt commitments, task manifests, per-task solved sets and the signed bundle are published.
- Standalone record verifier recomputes the paired statistics from the published solved sets; engine source is withheld under the CAIN-42 IP rule.
- Same-code reproduction in a separate process from a clean copy: 24/24 configuration checks agree.
- Public verification is **record-level**; the public verifier does not re-execute the engine.

## The ten questions

1. **What can CAIN-42 do now that its parent could not?** It can take a method acquired on one structural class (strings) and deploy it on a different structural class (integer vectors), where it beats a matched primitive search on sealed tasks.
2. **Which improvements survived independent evaluation?** None by an external reviewer. The method result survived the frozen salt commitments, sealed tasks and same-code reproduction only.
3. **Which improvements transferred to genuinely unfamiliar domains?** The *procedure* transferred from strings to integer vectors (this study). Learned content did not.
4. **Which approaches failed, regressed or caused negative transfer?** No negative transfer was observed here. The 16-random-macro arm was worse than the context arm; the extra 24,000 primitive candidates produced no gain.
5. **Did the research process itself improve?** Not tested in E231.
6. **Did any improvement survive fresh seeds and independent replication?** Fresh salts, yes; independent replication, no.
7. **What is the strongest remaining limitation?** Constructed domains, method-only transfer, unmatched primitive depth, small H1 effect, no external reviewer.
8. **What can an outside reviewer independently verify?** Salt commitments, task manifests, per-task solved sets, exact McNemar/Holm recomputation, the signed manifest, and the absence of engine source.
9. **Was proprietary source protected?** Yes: the public bundle contains evidence, task data and a verifier only; no engine source.
10. **Next highest-value experiment?** A content-transfer test: learn macros on one domain and evaluate them on a second domain with no target-domain development, against a random-macro control of the same size.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL.**
