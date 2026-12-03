# CAIN-42: GOVERNED RECURSIVE SELF-IMPROVEMENT
## Architecture, Experimental Evidence, Limitations and Open Research Questions

**FIRME AI CORPORATION · Technical Paper v1.0.0 · 2026-12-02**

> **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED · EXTERNAL REPRODUCTION: PENDING**

---

## 1. Executive scientific summary

KSR-20 tests whether a modified improvement procedure produces better future improvements than a frozen predecessor under matched resources on fresh protected tasks. At an identical per-generation budget and on two fresh salts with 96 worlds, a failure-diagnosis improver raises sealed capability from 0.4071 to 0.6063 on the training families and from 0.2114 to 0.3294 on unseen families, beats a random genome modification by 0.1775, and matches a twice-compute control at 25.7% of its evaluations. Selecting among genomes from one-generation development evidence (the KSR-20 meta-step) does not: it scores 0.5193, and applying it every generation does not compound. 13/16 preregistered hypotheses are supported; the negatives are preserved. The result is a bounded improver improvement in a constructed algebra, not recursive compounding, not Level E, and not AGI. No external review has been obtained.

The study is deterministic, uses no model calls in its confirmatory phase, and is evaluated on two fresh salts with 96 independent worlds. A separate evaluator process recomputed 1056 arm-world capabilities with zero mismatches. The adversarial suite returned **PASS**.

## 2. CAIN-42 architecture

CAIN-42 is a governed execution and evidence fabric. Its canonical loop is:

```
AGENT PROPOSES -> CAIN DECIDES -> MCPGATE ENFORCES -> SYSTEM EXECUTES
-> INDEPENDENT AGENT VERIFIES -> CLAWX PRESERVES
```

Seven moats — trust state, security-context continuity, trust graph, execution provenance, predictive trust, adversarial trust, and the autonomous trust control loop — are the substrate. This paper is about the research programme that runs *on* that substrate, not a new moat.

## 3. FIRME AI CORPORATION research scope

FIRME AI CORPORATION is a California corporation founded in October 2026 by Vincent Noriega (founder) with two co-founders. The research programme is pre-revenue, has no patents filed, and has no third-party audit. The team is three people.

## 4. Governed execution architecture

Every research action is meant to be an object a third party can check: a signed record, a hash chain, a Merkle root, and an offline verifier. KSR-20 honours this by emitting a canonical manifest and a standalone verifier. Research candidates cannot modify their own permissions, keys, evaluator or governance; in this study the improver never reads a sealed task
 and the evaluator never reads a development batch.

## 5. CAIN Studio, MCPGate and ClawX roles

- **CAIN Studio** is the hosted surface where a human sees decisions and evidence.
- **MCPGate** is the default-deny enforcement boundary. A single-use JIT capability authorizes
  an execution; replay is refused; revocation is immediate.
- **ClawX** is the evidence registry that preserves signed bundles.
KSR-20 adds no authority path. Its records are evidence, not permission.

## 6. RSI methodology and operational definitions

We separate five things that are routinely conflated:

| term | operational meaning in this paper |
|---|---|
| product improvement | the final library solves more sealed tasks |
| improvement accumulation | later generations retain earlier gains |
| full-loop repeatability | the same loop rerun from a frozen start reproduces the result |
| improver improvement | a modified procedure produces better *subsequent* improvements at matched cost |
| recursive compounding | the improved improver improves the next improver, measurably |

KSR-20 establishes **improver improvement** (first level) and **full-loop replication on a second salt**.
 It does **not** establish recursive compounding or Level E.

## 7. Historical research evolution

The line moved from constructed concept algebras (E93, E95, E129, E135) through calibration and decidability studies (RSD-1, SIA-1..6) to governed memory and lineage work (OEL, CLT, META-1, IOP-1/2, ORG-1/2). KSR-18 reported a mechanism-discovery gain; KSR-19 showed that a large part of that gain was ridge fitting plus raw-random comparison, and that at two-times candidates the engine's edge narrows to 30/18 (p=0.056). KSR-20 therefore starts from a **matched-compute** design.

## 8. KSR campaign results

| campaign | state | measured result |
|---|---|---|
| KSR-18 | sealed OMEGA-000001628 | mechanism discovery gain; interpretation narrowed by KSR-19 |
| KSR-19 | completed | engine 36/12 vs random+fit at equal candidates; 30/18 vs 2x (p=0.056) |
| KSR-20 | this paper | diagnosis improver +0.199 train / +0.118 transfer; meta-selection fails |

## 9. Mechanism-discovery research

A mechanism is a verified permutation admitted to a library. The improver proposes candidates from
 three sources: `pair` (compose two library items), `residual` (divide an unsolved target by an item),
 and `shared` (divide every unsolved target by every item and rank residuals by how many distinct
 failures produce them — failure diagnosis). The mechanism that matters is the diagnosis ranking.

## 10. Structural representation experiments

The representation is a permutation of Z/64; a task is a short composition of motifs. This is a
 deliberately bounded algebra: composition is exact and a task is solved when its target is an item
 or a composition of two items. The result is therefore a statement about *this* representation, not
 about programs or natural language.

## 11. Causal research memory

The causal-memory arm carries support weights across generations. It scores 0.6042
 against 0.6039 for a shuffled-memory control (difference 0.0002),
 inside the SESOI. We publish this as a negative: memory ordering is not a lever here.

## 12. Cross-lineage discovery

Isolated lineages score 0.4442; verified exchange 0.4664; pooled compute 0.6020.
 Exchange helps, but not by the preregistered 0.05, and it is not a substitute for compute.

## 13. Recursive improver comparisons

| arm | train | transfer | evaluations |
|---|---|---|---|
| A frozen | 0.4071 | 0.2114 | 178 |
| B meta (KSR-20) | 0.5193 | 0.2609 | 347 |
| B0 original meta | 0.5087 | 0.2687 | 683 |
| C random genome | 0.4288 | 0.2266 | 178 |
| D compute-matched | 0.4898 | 0.2578 | 347 |
| E 2x compute | 0.5872 | 0.3207 | 696 |
| F diagnosis | 0.6063 | 0.3294 | 179 |
| G full recursive | 0.5117 | 0.2760 | 670 |
| DG compute-matched G | 0.5849 | 0.3273 | 671 |
| MEM causal | 0.6042 | 0.3368 | 179 |
| MEM shuffled | 0.6039 | 0.3312 | 179 |

## 14. Second-order RSI experiments

The KSR-20 second-order step uses successive halving and cross-fitting over 18 genomes. It costs 347 evaluations and scores 0.5193. It does not beat the diagnosis genome (0.6063) or the compute-matched frozen control by the SESOI. The measured
 reason is selection noise: one generation of development evidence does not rank improvers reliably.

## 15. Six-domain evaluation

KSR-20 evaluates one constructed algebra and a near-transfer family set. A six-domain evaluation is
 **not** performed in this campaign and is not claimed. The broader programme has separate, bounded
 records for software repair, cybersecurity, mathematics and planning; none of them licenses a claim
 of broad generalization.

## 16. Statistical methodology

Primary unit: world; n=48 per salt, 96 pooled. SESOI 0.05. One-sided paired t for superiority,
 non-inferiority for H05. Holm-Bonferroni across H01-H11. MDE is reported for every contrast.
 Integrity gates H12-H16 are exact counts or threshold checks. No optional stopping.

## 17. Compute and API economics

| quantity | value |
|---|---|
| confirmatory model calls | 0 |
| API spent | $0.015236 of $6.00 |
| remaining | $5.984764 |
| diagnosis evals/world | 179 |
| 2x-compute evals/world | 696 |
| cost ratio | 0.2573 |

One paid call was made before the freeze: Opus was asked to propose a genome. It proposed
 `shared,4,2` — exactly the diagnosis genome. That is an independent convergence and is recorded
 as a design input, not as confirmatory evidence. No further call could change the deterministic result.

## 18. Governance and safety

Default deny; single-use JIT capabilities; replay refusal; revocation; tenant isolation; signed
 hash-chained evidence; offline verification. KSR-20's improver operates on a synthetic algebra
 and holds no production authority. No research candidate modified a key, evaluator or governance rule.

## 19. Reproducibility

The package ships frozen sources, salts, raw rows, the statistical script, an offline verifier and
 a tamper suite. Re-running the two commands reproduces the rows and the analysis. This is
 **record-level reproduction by the same team**, not an external review.

## 20. Negative and inconclusive findings

- **H07** — SIGNIFICANT_BELOW_SESOI
- **H10** — SIGNIFICANT_BELOW_SESOI
- **H16** — 
- **META_SELECTION_MECHANISM** — The KSR-20 meta-step chose a pair genome in most worlds even though the shared diagnosis genome was better; one-generation development scoring is a noisy selector.
- **RECURSION_DEGRADES** — Applying the meta-step every generation is worse than once.

## 21. Independent validation status

**0 external attestations.** The reproduction package and an Ed25519 attestation template are
 published. No independent researcher has signed a reproduction. Until one does, every claim here
 is same-team and record-level.

## 22. Scientific limitations

- Constructed permutation algebra with exact composition; not programs, language or a customer workload.
- Two salts on one host; no multi-host run; no independent reviewer.
- The diagnosis genome was designed by the operator (and independently proposed by the model); it
  is not an invented primitive.
- The meta-selection negative is specific to one-generation development scoring at this budget.
- H10 and H16 missed their preregistered thresholds; they are published as misses.
- The 'transfer' is near transfer within one generator family, not cross-domain.

## 23. Open research questions

1. What selection signal predicts sealed improver performance from development evidence?
2. Does the diagnosis mechanism transfer to a second algebra and to real code?
3. Can an improver invent a new diagnosis primitive rather than select a declared one?
4. Does any of this survive an external reviewer running the frozen package?

## 24. Future experimental roadmap

- **KSR-21:** a cross-fitted, paired selection signal, preregistered with MDE, tested against the
  diagnosis genome on fresh salts. Success = it selects the diagnosis genome in >=90% of worlds.
- **KSR-22:** port the diagnosis improver to a non-saturated real surface (code repair or ARC),
  blocked until the owner authorizes a hard budget ceiling.
- **Standing:** one signed external attestation. The counter stays 0 until an outsider signs.

## 25. Bibliography and evidence links

See `CAIN42_RSI_EVIDENCE_BIBLIOGRAPHY.md` and the claim-evidence matrix. All KSR-20 numbers come
 from `artifacts/ksr20/`; the paper is generated from those files, not typed by hand.

---

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED · EXTERNAL REPRODUCTION: PENDING**

Team: Vincent Noriega (founder) and his two co-founders. Never a one-person effort.
