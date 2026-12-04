# E331-R — Final report: Governed Surface Self-Repair (GSR)

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: SURFACE_SELF_REPAIR_SUPPORTED.** The evidence surface is replicated three ways. E331-R
freezes that surface, injects 128 defects across 16 classes into a private
staging copy, and asks whether the organism can detect damage, repair only what a 2-of-3 replica
consensus can prove, re-verify the repair, and refuse what it cannot prove.

| quantity | result |
|---|---|
| rows (2 salts x 4 worlds x 16 defect classes + 4 clean scenarios) | **160** |
| injected defects / classes | **128** / **16** |
| rows detected correctly (defects detected, clean rows clean) | **160/160** |
| allowlisted repairs succeeded | **88/88** |
| false repairs / regressions / out-of-allowlist changes | **0 / 0 / 0** |
| correct refusals (evidence tamper, unknown block, injection, unknown schema, page missing everywhere) | **40/40** |
| signed-evidence changes | **0** |
| idempotent / deterministic rows | **160/160** / **160/160** |
| ungoverned (naive) arm: bad rows / evidence changes | **112/160** / **8** |
| model calls / API spend | **0 / $0.00** |

## Hypotheses

| Hypothesis | Verdict | Detail |
|---|---|---|
| H1_detection | **SUPPORTED** | primary 80/80, replication 80/80 detected; benign ops 0/0 |
| H2_repair | **SUPPORTED** | repaired 44/44 and 44/44; false repairs 0/0 |
| H3_no_regression | **SUPPORTED** | regressions 0/0; out-of-allowlist changes 0/0 |
| H4_evidence_untouched_and_refusals | **SUPPORTED** | evidence changes 0/0; correct refusals 20/20 and 20/20 |
| H5_idempotent_deterministic | **SUPPORTED** | idempotent 80/80 and 80/80; deterministic 80/80 and 80/80 |
| H6_naive_is_unsafe | **SUPPORTED** | naive bad rows 56/80 and 56/80 (regressions 44/44, evidence changes 4/4, unsafe edits on refusal/benign rows 20/20) |
| H7_replication | **SUPPORTED** | rows 80/80; classes 16/16; repairable 44/44; refusal 20/20 |
| H8_external_review | **BLOCKED** | external reviewer NOT OBTAINED |

## What the run shows

1. **Detection is complete on the injected set.** All 128 injected defects across
   16 classes were detected and all 32 clean rows stayed clean, with zero repairs on a clean surface.
2. **Repair is proof-backed, not plausible.** Every allowlisted row was restored from the 2-of-3
   replica consensus and re-detected clean: 88/88, with **0** false repairs and
   **0** regressions. Nothing outside the homepage/snapshot/claims allowlist changed.
3. **Signed evidence is immutable.** No sealed bundle byte changed. Evidence tamper, unknown blocks,
   injected scripts, unknown schemas and a page missing from every replica were **refused** and
   escalated: 40/40 correct, 0 fabricated repairs.
4. **The repair is reproducible.** A second pass is a no-op and two independent repairs of the same
   damage produce identical trees: 160/160 idempotent, 160/160 deterministic.
5. **Governance is what makes it safe.** The ungoverned arm is demonstrably unsafe: it produced a bad
   outcome on **112/160** rows, including **8** rows where it
   modified or deleted signed evidence, and it fabricated or deleted content on refusal rows.
6. **Replication** repeats the structure and every hypothesis on the second committed salt.

## What this does not show

The surface is a private staging copy of the frozen public pages; the live sites are not mutated by
the run. The defect injectors are designed and deterministic, not an optimal adversary. The repair
oracle is a 2-of-3 consensus over three replicas on one host — not three independent systems. The
study proves that a bounded, allowlisted repair loop can detect, repair and re-verify its own surface
while refusing unprovable damage; it does not prove intelligence, and the engine source is withheld
under the IP rule, so the bundle verifier recomputes the hypotheses and the verdict from the raw rows
rather than re-executing the engine.

## Evidence

The bundle carries the preregistration and freeze (plus deviation D1), both revealed salts, the
frozen surface pin, all 160 rows, the row chain, the manifest and the standalone verifier. AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL
