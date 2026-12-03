# E232 — Content transfer, depth-matched controls, drift, mechanism selection and a 5-generation chain

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict: `CONTENT_TRANSFER_SUPPORTED` (bounded).** A frozen source-domain knowledge library transferred to a different state space and length with **no target development**, beating a size- and length-matched random library on the main salt (+13/−1, exact McNemar p = 9.16×10⁻⁴), on a fresh replication salt (+18/−0, p = 3.81×10⁻⁶), in a third state space (+10/−0, p = 9.77×10⁻⁴) and in reverse transfer (+11/−0, p = 4.88×10⁻⁴). The transfer was confined to the **shared-concept subset**; the target-only subset showed no transfer (content 0, random 1 on the main salt).

The same evolution produced **negative results** on learning-mechanism selection and multi-generation RSI: the source-validation promotion rule promoted a degenerate mechanism (`M3_strict_validation`, 0 macros) that solved 0 target tasks, and the 5-generation chain produced **0 promotions**.

## Design

| Item | Value |
|---|---|
| Source | Z6 sequences, length 7–10; 48 single-chunk development tasks, 12 validation, 20 sealed |
| Target | Z101 vectors, length 6; 20 shared-concept + 20 target-only tasks; 5 examples + 7 held-out |
| Target filter | primitive 60,000-candidate depth-8 search cannot solve examples + held-out |
| Content arm | exact frozen source macros + target primitives; **no target development** |
| Random arm | same count and length multiset, random op sequences |
| Scratch / compute | primitives only, 60,000 / 120,000 candidates |
| Depth matching | max 6 primitives, max 8 library entries for every arm |
| Target-dev upper bound | learned on 20 target development tasks, reported separately |
| Fresh salts | 4 committed pairs (main, replication, third state space, reverse) |
| Compute | 1,630 s wall, 0 model calls, $0 |

## A. Direct frozen content transfer

| Salt pair | Content | Random | Scratch | 2× compute | Target-dev upper |
|---|---|---|---|---|---|
| Main (Z6 → Z101) | **13/40** | 1/40 | 0/40 | 9/40 | 9/40 |
| Replication | **21/40** | 3/40 | 0/40 | — | — |
| Third state space (Z6 → Z13, length 8) | **13/30** | 3/30 | 0/30 | — | — |
| Reverse (Z101 → Z6) | **14/30** | 3/30 | 0/30 | — | — |

Main shared subset (20 tasks): **content 13, random 0, scratch 0**. Main target-only subset (20): **content 0, random 1, scratch 0**. Third-domain shared subset (15): content 12, random 2.

The content advantage is real but **restricted to concepts the target reuses from the source**. It is not a claim of open-world transfer to new concepts.

## B. Depth-matched fairness and the source of the gain

- Candidate budget: 60,000 for every arm; 120,000 only for the compute control.
- Maximum primitive depth: 6 for every arm.
- Maximum library entries: 8 for every arm.
- Content and random libraries: 9 macros each, all length 2, identical memory size.
- The frozen generation-1 library was also evaluated (`frozen_gen1`), so the gain is not merely “more library”.
- Wall clock is reported per arm (content 34.8 s, random 41.5 s, scratch 35.9 s, compute 68.5 s, gen-1 31.5 s, target-dev upper 21.9 s).
- The target-dev upper bound solved 9/40, **below** content 13/40: 20 target development tasks were not enough to learn the shared vocabulary that the frozen source library already held.

## C. Cross-domain abstraction (bounded)

Three state spaces and one reverse direction were tested. Content beat random in all four. Graph-structured and rule-based environments were **not built** and are not claimed. This is cross-*state-space* content transfer, not general abstraction discovery.

## D. Drift, retention and negative transfer

Shared concepts were reversed in phase 2. Target-only concepts stayed valid.

| Arm | Phase-2 solved (20) | Original-target retention (40) |
|---|---|---|
| Full inherited library | 1 | 13 |
| Selective retention | 3 | — |
| Confidence-ordered | 1 | — |
| Reset (primitives) | 0 | 0 |
| Fresh learning on drift dev | 3 | 7 |

Inherited knowledge neither helped nor materially harmed phase 2 (full vs reset +1/−0, p = 0.5); it simply did not apply. Selective retention and fresh learning each recovered 3 tasks. The result supports **revision/adaptation**, not a negative-transfer catastrophe.

## E. Learning-mechanism selection — FAILED

| Variant | Macros | Source validation | Target solved |
|---|---|---|---|
| M0 frequency, cap 24 | 9 | 12/12 | 13 |
| M1 min frequency 2 | 8 | 12/12 | 13 |
| M2 cap 12 | 9 | 12/12 | 13 |
| **M3 strict validation (promoted)** | **0** | 12/12 | **0** |
| M4 short-first | 9 | 12/12 | 13 |

The promotion rule (“source validation only, ties by source development, then fewer macros”) selected the degenerate M3 variant because it tied on validation and had the fewest macros. It solved 0 target tasks: **−13** against M0. This is a genuine flaw in the selection rule, preserved as a negative result. The target was not used for promotion.

## F. Five-generation recursive chain — PLATEAU

Zero valid promotions. Every mutation tied on source validation (12/12) and source development (48), so none was accepted. The sealed target scores of the rejected candidates were 13, 13, 0 (M3), 13, 13. **No recursive improvement is claimed.** A tie-break that rewards cheaper mechanisms without a capability margin is unsafe.

## Gates

| Gate | Status |
|---|---|
| G1 baseline reconciled | PASS |
| G2 direct frozen transfer | PASS (shared concepts only) |
| G3 depth-matched controls | PASS |
| G4 cross-domain abstractions | PARTIAL (3 state spaces + reverse; no graph/rule domains) |
| G5 continual knowledge | PARTIAL (adaptation recovers 3/20; full knowledge neither helps nor harms) |
| G6 negative transfer | PASS (measured; no harm observed) |
| G7 learning mechanism | **FAIL** (degenerate promotion, −13) |
| G8 recursive improvement | **FAIL** (0 promotions, plateau) |
| G9 fresh-salt replication | PASS |
| G10 governance | PARTIAL (local read-only compute; publication OMEGA-sealed; no MCPGate execution) |
| G11 offline verification | PASS after bundle verification |
| G12 public claims accurate | PASS after publication checks |

## The ten questions

1. **What can CAIN-42 do now that its parent could not?** Carry a frozen library of acquired 2-op knowledge into a different state space/length with no target development, and beat a size-matched random library on reused concepts.
2. **Which improvements survived independent evaluation?** None by an external reviewer. The record survived frozen salts, a standalone verifier, tamper fixtures and same-code reproduction.
3. **Which improvements transferred?** Reused 2-op concepts, across Z6→Z101, Z6→Z13 and Z101→Z6.
4. **Which failed or regressed?** Transfer to new target concepts (0/20); the automatic mechanism-selection rule (−13 target tasks); the 5-generation chain (0 promotions).
5. **Did the research process itself improve?** No.
6. **Did any improvement survive fresh seeds and independent replication?** Fresh salts, yes; independent replication, no.
7. **Strongest remaining limitation:** designed vocabulary transfer; source tasks are single chunks; target shared tasks are compositions of those chunks; no external reviewer.
8. **What can an outside reviewer verify?** Salt commitments, task manifests, per-task programs/outcomes, exact McNemar/Holm, signature, Merkle root, the absence of engine source, and the recorded negative results.
9. **Was source protected?** Yes: evidence and verifier only; engine source withheld; no credentials or secrets.
10. **Next highest-value experiment:** a **non-vocabulary** transfer test where the target’s new concepts are compositions of source concepts but the mapping is not identity (renamed/permuted/reordered chunks), plus a corrected mechanism-selection rule that requires a capability margin and rejects degenerate zero-macro candidates.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL.**
