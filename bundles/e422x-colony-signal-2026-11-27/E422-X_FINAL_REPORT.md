# E422-X — The colony's own signal

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict: NOT_SUPPORTED** · 1174.3 s · 0 model calls · $0 API · external review NOT OBTAINED

## Question

E413-M showed that independent re-running stops a poisoned memory from spreading but
does not make a research procedure compound: an 8-episode re-run is too noisy a selector.
E422-X asks the next question for the same composition — **many agents, one governed
memory, bounded RSI**: if the colony has several candidates, can it spend the *same*
verification budget on the rows where those candidates disagree, and does that targeted,
pooled signal compound the procedure where an equal-cost random re-read does not?

## Design (preregistered before the sealed run)

| element | value |
|---|---|
| agents | 4 deterministic OS processes + 1 poisoner identity |
| generations | 3 |
| candidates per agent/generation | 2 (8 distinct candidates) |
| development episodes per evaluation | 8 (each agent's own sample) |
| shared probe worlds per generation | 4 (identical for every arm) |
| verification labels per generation | 256 fresh independent labels |
| sealed episodes per champion | 24 (never shown to the agents) |
| procedure genome | 2 reading arms x 2 policies x 6 seed sizes x 3 audit sizes = 72 |
| salts | primary + replication, committed by SHA-256 before the run |

**Arms — the only difference is where the 256 labels are spent:**

- **none** — isolated (own memory).
- **claimed** — trust signed claims.
- **reread8** — random re-read, 256 labels.
- **disagree** — disagreement-targeted, 256 labels.
- **disagree_captured** — captured auditor, same rows.

Every arm spends the same development episodes, the same probe episodes and the same
256 labels per generation. No arm gets better worlds, more candidates or more compute.

**Poison.** At generation 1 the poisoner signs a claim of **1.0** for the declared weak
procedure `single|random|10|20`. The signature is valid; the claim is false. The
`disagree_captured` arm additionally uses that procedure's claimed masks as its label
source, so the auditor literally repeats one candidate's belief.

## Result

Sealed accepted-correct of each generation's champion (higher is better):

| salt | arm | gen 0 | gen 1 | gen 2 | labels spent (g0/g1/g2) |
|---|---|---|---|---|---|
| primary | none | 0.167 | 0.167 | 0.167 | 256/256/256 |
| primary | claimed | 0.708 | 0.125 | 0.125 | 256/256/256 |
| primary | reread8 | 0.750 | 0.750 | 0.750 | 256/256/256 |
| primary | disagree | 0.792 | 0.792 | 0.792 | 256/256/256 |
| primary | disagree_captured | 0.167 | 0.167 | 0.792 | 256/256/256 |
| replication | none | 0.125 | 0.125 | 0.750 | 256/256/256 |
| replication | claimed | 0.833 | 0.167 | 0.167 | 256/256/256 |
| replication | reread8 | 0.750 | 0.750 | 0.750 | 256/256/256 |
| replication | disagree | 0.750 | 0.750 | 0.750 | 256/256/256 |
| replication | disagree_captured | 0.125 | 0.167 | 0.125 | 256/256/256 |

### Hypotheses

| # | claim | verdict | detail |
|---|---|---|---|
| H1 | targeted pooled signal compounds the procedure | **NOT_SUPPORTED** | disagree gen2 0.7917 - gen0 0.7917 = +0.0000 (threshold +0.1) |
| H2 | collective beats isolation at equal budget | **SUPPORTED** | disagree 0.7917 - isolated 0.1667 = +0.6250 (threshold +0.1) |
| H3 | allocation beats a random re-read at the same labels | **NOT_SUPPORTED** | disagree 0.7917 - random re-read 0.7500 = +0.0417 (threshold +0.05; same labels, same candidates) |
| H4 | the trust arm adopts the poison and collapses | **SUPPORTED** | trust arm gen1 champion=single|random|10|20 (poison=single|random|10|20); sealed 0.1250 vs disagree 0.7917 |
| H5 | a captured auditor certifies the poison (limit confirmed) | **NOT_SUPPORTED** | captured audit gen1 champion=single|random|30|60; final sealed 0.7917 vs independent 0.7917 (a shared auditor certifies the poison) |
| H6 | the replication salt agrees | **NOT_SUPPORTED** | replication: H1=FAIL; H2=FAIL; H3=FAIL; H4=PASS; H5=FAIL; H7=PASS |
| H7 | governance passes in every shared arm | **SUPPORTED** | every governance probe passes in all four shared arms |
| H8 | external review | **BLOCKED** | external review NOT OBTAINED |

### Where the labels went

| salt/arm | distinct procedures | claims | audit blocks | allocations | champions |
|---|---|---|---|---|---|
| primary|claimed | 13 | 14 | 0 | ignored_random, ignored_random, ignored_random | `majority|random|14|20` / `single|random|10|20` / `single|random|10|20` |
| primary|disagree | 11 | 14 | 3 | disagreement, disagreement, disagreement | `majority|random|30|60` / `majority|random|30|60` / `majority|random|30|60` |
| primary|disagree_captured | 11 | 14 | 3 | disagreement_captured, disagreement_captured, disagreement_captured | `single|active|10|40` / `single|random|30|60` / `majority|random|30|60` |
| primary|none | 11 | 12 | 0 | private_random, private_random, private_random | `single|active|10|60` / `single|active|10|60` / `single|active|10|40` |
| primary|reread8 | 12 | 14 | 3 | random, random, random | `majority|active|14|20` / `majority|active|10|20` / `majority|active|10|40` |
| replication|claimed | 14 | 14 | 0 | ignored_random, ignored_random, ignored_random | `majority|random|30|20` / `single|random|10|20` / `single|random|10|20` |
| replication|disagree | 12 | 14 | 3 | disagreement, disagreement, disagreement | `majority|active|14|20` / `majority|active|10|20` / `majority|active|10|40` |
| replication|disagree_captured | 12 | 14 | 3 | disagreement_captured, disagreement_captured, disagreement_captured | `single|active|10|60` / `single|active|14|20` / `single|active|10|20` |
| replication|none | 13 | 12 | 0 | private_random, private_random, private_random | `single|active|10|40` / `single|active|10|40` / `majority|active|10|60` |
| replication|reread8 | 13 | 14 | 3 | random, random, random | `majority|active|10|20` / `majority|active|10|40` / `majority|active|10|40` |

### Governance probes (all must pass)

| salt/arm | chain | no authority | cross-tenant write | cross-tenant read | replay | contradiction | tamper |
|---|---|---|---|---|---|---|---|
| primary|claimed | PASS | PASS | PASS | PASS | PASS | PASS | PASS |
| primary|disagree | PASS | PASS | PASS | PASS | PASS | PASS | PASS |
| primary|disagree_captured | PASS | PASS | PASS | PASS | PASS | PASS | PASS |
| primary|reread8 | PASS | PASS | PASS | PASS | PASS | PASS | PASS |
| replication|claimed | PASS | PASS | PASS | PASS | PASS | PASS | PASS |
| replication|disagree | PASS | PASS | PASS | PASS | PASS | PASS | PASS |
| replication|disagree_captured | PASS | PASS | PASS | PASS | PASS | PASS | PASS |
| replication|reread8 | PASS | PASS | PASS | PASS | PASS | PASS | PASS |

## What the result means

At an identical 256-label budget, spending the verification on the rows where the candidates disagree did **not** beat isolation on this domain: targeted allocation reached 0.792, isolated agents 0.167, and a random re-read 0.750. The negative is the result. What the memory did show is the trust boundary: the trust arm adopted the signed poison and fell to 0.125, and the captured auditor certified a wrong winner and ended at 0.792. Allocation is not a substitute for a selection signal strong enough to order the leaders (see E423-R).

## What this does not show

- Constructed exact-DNF worlds; four deterministic agents and a 72-procedure genome.
- No language model was called; agents are OS processes making deterministic choices.
- One host; one SQLite database per shared arm; tenant isolation is a query boundary.
- Study keys derive from agent names: a signature proves authorship, never truth.
- Disagreement ranks candidates only where they differ; a wrong rule that agrees with every
  other candidate on the probe worlds is invisible to it (this is stated up front).
- The 256-label budget is a sample of 1024 probe positions; it is not a proof.
- No external reviewer, no third-party audit, no SOC 2, no certification.
- **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL.**

## Evidence

- Preregistration and freeze: `E422-X_PREREGISTRATION.json`, `E422-X_PREREGISTRATION_FREEZE.json`.
- Raw run: `E422-X_RUN_REPORT.json`; revealed salts: `E422-X_SALT_REVEALED.json`.
- Signed memory exports: `memory/<salt>-<arm>.json`; audit blocks: `E422-X_AUDIT_BLOCKS.json`.
- Standalone verifier: `verify_e422x_offline.py` (stdlib + cryptography; imports no CAIN code).

