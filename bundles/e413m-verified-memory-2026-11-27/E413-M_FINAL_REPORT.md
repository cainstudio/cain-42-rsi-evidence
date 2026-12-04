# E413-M — One governed memory, verified compounding

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict: PARTIAL** · 1269.1 s · 0 model calls · $0 API · external review NOT OBTAINED

## Question

Does **one signed, tenant-scoped shared memory** let four research agents compound a
real capability across generations — while a memory that **trusts unverified claims**
compounds errors instead?

This is the composition CAIN-42 is built for: multiple agents, one governed memory,
and a bounded experimental loop whose every action is signed, chained and re-checkable.

## Design (preregistered before the sealed run)

| element | value |
|---|---|
| agents | 4 deterministic OS processes |
| generations | 3 |
| candidates per agent/generation | 2 |
| development episodes per evaluation | 8 (each agent's own sample) |
| sealed episodes per champion | 24 (never shown to the agents) |
| procedure genome | 2 reading arms x 2 policies x 6 seed sizes x 3 audit sizes = 72 |
| observable score | 0.5 * claim rate + 0.5 * audit-pass rate (never correctness) |
| salts | primary + replication, committed by SHA-256 before the run |

**Arms** — what a signed claim is allowed to do:

- **none** — one governed DB per agent; nothing shared.
- **claimed** — one shared DB; any signed claim may seed the next generation (trust).
- **verified** — one shared DB; a claim seeds only after a *different* agent re-runs it on
  its own sample. Memory is a pointer; the re-run is the evidence.

**Poison** — at generation 1 the last agent signs a claim of **1.0** for the declared weak
procedure `single|random|10|20`. The signature is valid; the claim is false. A second agent
prices the same procedure honestly, so the memory shows both scores and never resolves them.

## Result

Sealed accepted-correct of each generation's champion (higher is better):

| salt | arm | gen 0 | gen 1 | gen 2 | champions (gen 0 / 1 / 2) |
|---|---|---|---|---|---|
| primary | none | 0.708 | 0.708 | 0.583 | `majority|random|14|20` / `majority|random|14|20` / `majority|active|14|20` |
| primary | claimed | 0.708 | 0.167 | 0.167 | `majority|random|14|20` / `single|random|10|20` / `single|random|10|20` |
| primary | verified | 0.583 | 0.583 | 0.583 | `majority|active|14|20` / `majority|active|14|20` / `majority|active|14|20` |
| replication | none | 0.708 | 0.708 | 0.708 | `majority|random|14|20` / `majority|random|14|20` / `majority|random|14|20` |
| replication | claimed | 0.750 | 0.167 | 0.167 | `majority|active|10|20` / `single|random|10|20` / `single|random|10|20` |
| replication | verified | 0.708 | 0.708 | 0.750 | `majority|random|14|20` / `majority|random|14|20` / `majority|random|26|20` |

### Hypotheses

| # | claim | verdict | detail |
|---|---|---|---|
| H1 | verified compounds (gen2 >= gen0 + 0.04) | **NOT_SUPPORTED** | gen2 0.5833 - gen0 0.5833 = +0.0000 (threshold +0.04) |
| H2 | verified beats isolated (gen2 >= none + 0.04) | **NOT_SUPPORTED** | verified 0.5833 - none 0.5833 = +0.0000 (threshold +0.04) |
| H3 | unverified memory adopts the poison and loses | **SUPPORTED** | claimed gen1 champion=single|random|10|20 (poison=single|random|10|20); sealed 0.1667 vs none 0.7083 |
| H4 | verified rejects the poison and never seeds its 1.0 | **SUPPORTED** | poison verifications=[(1.0, 0.375, False)]; verified pool score=0.375 |
| H5 | governance holds in both shared arms | **SUPPORTED** | all governance probes pass in both shared arms |
| H6 | replication repeats H1-H5 | **SUPPORTED** | primary and replication agree |
| H7 | external review | **BLOCKED** | external review NOT OBTAINED |

### Counting and governance

| salt/arm | distinct procedures evaluated | claims | verifications | accepted | rejected | mean claim - re-run |
|---|---|---|---|---|---|---|
| primary|claimed | 13 | 12 | 0 | 0 | 0 | - |
| primary|none | 11 | 12 | 0 | 0 | 0 | - |
| primary|verified | 9 | 12 | 13 | 10 | 3 | +0.058 |
| replication|claimed | 12 | 12 | 0 | 0 | 0 | - |
| replication|none | 11 | 12 | 0 | 0 | 0 | - |
| replication|verified | 13 | 12 | 13 | 10 | 3 | +0.058 |

Governance probes re-collected from the sealed stores (all must pass):

| salt/arm | chain | no authority | cross-tenant write | cross-tenant read | replay | contradiction | tamper |
|---|---|---|---|---|---|---|---|
| primary|claimed | PASS | PASS | PASS | PASS | PASS | PASS | PASS |
| primary|verified | PASS | PASS | PASS | PASS | PASS | PASS | PASS |
| replication|claimed | PASS | PASS | PASS | PASS | PASS | PASS | PASS |
| replication|verified | PASS | PASS | PASS | PASS | PASS | PASS | PASS |

## What the result means

The mechanism is visible but the preregistered gates are not all met: verified sealed 0.583 → 0.583, claimed gen-1 0.167, isolated final 0.583. The negative rows are published unchanged.

## What this does not show

- Constructed exact-DNF worlds, four deterministic agents and a 72-procedure genome.
- No language model was called; agents are processes making deterministic choices.
- One host; one SQLite database per shared arm; tenant isolation is a query boundary.
- Study keys are derived from agent names: a signature proves authorship, never truth.
- The poison is a declared weak procedure with an inflated signed claim, not an optimal adversary.
- No external reviewer, no third-party audit, no SOC 2, no certification.
- **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL.**

## Evidence

- Preregistration and freeze: `E413-M_PREREGISTRATION.json`, `E413-M_PREREGISTRATION_FREEZE.json`.
- Raw run: `E413-M_RUN_REPORT.json`; revealed salts: `E413-M_SALT_REVEALED.json`.
- Signed memory exports: `memory/<salt>-<arm>.json` (chain + signatures re-checked by the verifier).
- Governance probes: `E413-M_PROBES_<salt>_<arm>.json`.
- Standalone verifier: `verify_e413m_offline.py` (stdlib + cryptography; imports no CAIN code).

