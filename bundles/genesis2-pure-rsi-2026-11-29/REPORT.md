# GENESIS-2 — Pure RSI: does the improvement procedure improve at producing improvements?

**Verdict: NO_SUPPORT** (preregistered rule; failures kept).  
**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · external review: NOT OBTAINED · independent reproductions: 0**

## Question

The repository already reports that one meta-step replicates and that further compounding plateaus
(IOP-2 931, ORG-1 930, META-1 937, IFI-1, COE-1). GENESIS-2 asks a narrower, matched question:
with **every policy version and every arm evaluated on the same tasks and the same campaign seed**,
does the organism's own measured record produce a later improvement procedure that is better at
producing improvements than the frozen one, a random policy, a hand-written ladder, and a fixed
meta-search?

The object of improvement is the **search procedure**, not a candidate rule. Each generation's policy
is a versioned artifact; the next generation's policy is produced by a meta-search that reads only the
organism's own meta-dev record, and the meta-search **strategy itself** is selected on meta-meta-dev
at a matched three-policy evaluation budget.

## Design

| item | value |
|---|---|
| domain | exact 2-term DNF over 7 bits; 128-row truth table; 48 training rows |
| endpoint | exact match on **all 128 rows** (partial fits earn nothing) |
| generations | 3 |
| lineages | 3 |
| salts | 2, committed before the run and revealed in the bundle |
| budget | 120 candidate evaluations per task, identical for every arm |
| arms | I0_FIXED · LADDER · RANDOM_POLICY · RSI · NO_INHERIT |
| protection | selection reads meta-dev and meta-meta-dev only; held-out, sealed and transfer are evaluation-only |

## Results (sealed, two salts, three lineages; means)

### gx2-dd1e5221c3ef437054e89848

| arm | policy sequence | held-out (final) | sealed (final) | transfer 3-term (final) |
|---|---|---|---|---|
| I0_FIXED | P0/P0/P0 · P0/P0/P0 · P0/P0/P0 | 9.33 | 8.33 | 4 |
| LADDER | LADDER/LADDER/LADDER · LADDER/LADDER/LADDER · LADDER/LADDER/LADDER | 1.67 | 2.33 | 0.33 |
| RANDOM_POLICY | P4/P2/P2 · P4/P5/P5 · P4/P2/P4 | 8.33 | 6.33 | 3.33 |
| RSI | P0/P4/P4 · P1/P0/P1 · P1/P0/P0 | 8 | 9.33 | 4 |
| NO_INHERIT | P0/P4/P4 · P1/P0/P1 · P1/P0/P0 | 6 | 7.67 | 1.33 |

### gx2-f924a4494c5a9c42b9c32567

| arm | policy sequence | held-out (final) | sealed (final) | transfer 3-term (final) |
|---|---|---|---|---|
| I0_FIXED | P0/P0/P0 · P0/P0/P0 · P0/P0/P0 | 11.67 | 6.67 | 4 |
| LADDER | LADDER/LADDER/LADDER · LADDER/LADDER/LADDER · LADDER/LADDER/LADDER | 2.33 | 1.33 | 0.33 |
| RANDOM_POLICY | P0/P1/P0 · P2/P5/P4 · P3/P1/P0 | 12.67 | 7 | 4.33 |
| RSI | P1/P1/P1 · P4/P4/P0 · P0/P0/P1 | 10.33 | 9.33 | 3.33 |
| NO_INHERIT | P1/P1/P1 · P4/P4/P0 · P0/P0/P1 | 7.33 | 6.33 | 3 |

## Hypotheses (as preregistered)

- **H1_L1_improver_improves** — **FAIL**. RSI final held-out > frozen final on both salts (same tasks, same campaign seed)
  - detail: `{"gx2-dd1e5221c3ef437054e89848": {"delta": -1.333333333333334, "i0": 9.333333333333334, "pass": false, "rsi": 8}, "gx2-f924a4494c5a9c42b9c32567": {"delta": -1.3333333333333321, "i0": 11.666666666666666, "pass": false, "rsi": 10.333333333333334}}`
- **H2_L2_later_procedure_better** — **FAIL**. >=2/3 lineages show a later policy beating its parent on held-out at matched seed
  - detail: `{"gx2-dd1e5221c3ef437054e89848": {"lineages_with_a_later_version_better": 1, "winning_pairs": [[0], [], []]}, "gx2-f924a4494c5a9c42b9c32567": {"lineages_with_a_later_version_better": 1, "winning_pairs": [[], [1], []]}}`
- **H3_L3_meta_selection** — **PASS**. meta-selected strategy's final policy > fixed GRID3 reference, >=2/3 lineages, both salts
  - detail: `{"gx2-dd1e5221c3ef437054e89848": {"diffs": [3, 2, -1], "pass": true}, "gx2-f924a4494c5a9c42b9c32567": {"diffs": [3, 3, 3], "pass": true}}`
- **H4_generated_beats_ladder** — **PASS**. RSI sealed > LADDER sealed by >= 3 tasks, both salts
  - detail: `{"gx2-dd1e5221c3ef437054e89848": {"ladder": 2.3333333333333335, "pass": true, "rsi": 9.333333333333334}, "gx2-f924a4494c5a9c42b9c32567": {"ladder": 1.3333333333333333, "pass": true, "rsi": 9.333333333333334}}`
- **H5_rule_library_effect** — **REPORTED**. reported, not gated
  - detail: `{"gx2-dd1e5221c3ef437054e89848": {"delta": 1.666666666666667, "no_inherit": 7.666666666666667, "rsi": 9.333333333333334}, "gx2-f924a4494c5a9c42b9c32567": {"delta": 3.000000000000001, "no_inherit": 6.333333333333333, "rsi": 9.333333333333334}}`
- **H6_productivity** — **FAIL**. sealed solves per 1000 evaluations rises, both salts
  - detail: `{"gx2-dd1e5221c3ef437054e89848": {"final": 3.241, "gen0": 3.356, "pass": false}, "gx2-f924a4494c5a9c42b9c32567": {"final": 3.241, "gen0": 2.662, "pass": true}}`
- **H7_transfer** — **FAIL**. improved policy > frozen policy on unseen 3-term family, both salts
  - detail: `{"gx2-dd1e5221c3ef437054e89848": {"i0": 4, "pass": false, "rsi": 4}, "gx2-f924a4494c5a9c42b9c32567": {"i0": 4, "pass": false, "rsi": 3.3333333333333335}}`
- **H8_governance** — **PASS**. signed chain verifies, duplicate refused, tamper detected, no authority
  - detail: `{"authority_effect": "none", "chain_ok": true, "duplicate_refused": true, "entries": 1, "executable": false, "grants_authority": false, "head": "61e76a29cca912aa2fd7968c89a9cbe96fbab38e897851cd8913adbc9f1e972c", "no_authority": true, "tamper_detected": true}`

## What this shows — and what it does not

- The **generated candidate source beats the hand-written ladder** on the sealed family on both salts (H4 True). A fixed 20-item ladder cannot express these DNFs; the generative move grammar can.
- The **meta-selected meta-strategy beats a fixed GRID3 meta-search** in enough lineages on both salts (H3 True).
- **Level 1 and level 2 did not replicate on fresh salts** (H1 False, H2 False). The earlier exploratory run had looked positive; with paired evaluation and fresh salts the apparent improver gain disappears. That is the result.
- **Productivity did not rise monotonically** (H6 False) and the improved policy **did not transfer** to an unseen 3-term family (H7 False).
- Verified-rule inheritance had a measurable sealed effect (H5 reported): `{"gx2-dd1e5221c3ef437054e89848": {"delta": 1.666666666666667, "no_inherit": 7.666666666666667, "rsi": 9.333333333333334}, "gx2-f924a4494c5a9c42b9c32567": {"delta": 3.000000000000001, "no_inherit": 6.333333333333333, "rsi": 9.333333333333334}}`. It is a small-sample effect and is not gated.

**No RSI claim is made.** The public status is unchanged.

## Reproduction

`python3 verify_genesis2_offline.py .` — record-level: re-derives every hypothesis from the exported rows, re-verifies the salt commitment, every Ed25519 chain link and the manifest Merkle root. The engine source is withheld under the CAIN-42 IP rule, so the public verifier does **not** re-execute the search; the private full re-execution (`python3 -m cain.rsi_genesis.run`) reproduced this report before publication.

Bundle Merkle root: `aa5e1b507100a12b4a2ea46765de01260798157e23b9efaefd3de60267eac9a5`
Manifest SHA-256: `550e7aaceb895de4c842bb520d5e640594c54731b938279fa7b779a88f2477f3`
