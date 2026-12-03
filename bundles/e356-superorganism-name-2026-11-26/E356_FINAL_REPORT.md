# E356 — Final report: Superorganism Name Test v2 (Non-Inferiority, Equal Budget)

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: SUPERORGANISM_NAME_SUPPORTED.** **Name rule outcome: `superorganism (candidate)`.**

**Scope (must travel with the name):** governed collective correctness under Byzantine error at matched label cost; it does not support general research superiority (E155/E79/E157 negative)

E155's colony arms collapsed to the same researcher and its sealed name rule reverted the name. E355
was the first fresh name test: the colony beat the liar-only single 40/48 vs 0/48 (replication 38 vs 0)
but missed its own gates on the honest control (38-39/48 vs >=40) and on a realized-read ratio (79.8%
vs 80%). E356 pre-specified a corrected rule **before its own run**, with fresh salts: exact McNemar,
non-inferiority on the honest control, and equal budget by design.

| quantity | result |
|---|---|
| worlds x salts | **24 x 2** |
| episodes (2 panels x 2 arms x 2 policies x 24 x 2) | **384** |
| primary one-liar: colony / single | **40/48** / **0/48** |
| primary exact McNemar | **p = 9.09e-13** (b=40, c=0) |
| replication one-liar: colony / single | **42/48** / **0/48** |
| replication exact McNemar | **p = 2.27e-13** |
| honest control primary: colony / single | **40/48** / **41/48** |
| honest control replication: colony / single | **42/48** / **43/48** |
| budget | single **300** rows vs colony **100 rows x 3 reads** |
| model calls / API spend | **0 / $0.00** |

## Hypotheses

| Hypothesis | Verdict | Detail |
|---|---|---|
| H1_collective_beats_single_under_a_liar | **SUPPORTED** | primary: colony >=30/48, single <=6/48, difference >=24, exact McNemar p < 1e-6 |
| H2_honest_non_inferiority | **SUPPORTED** | with honest oracles the colony is non-inferior to the single (within 2/48) and >=35/48 on both salts |
| H3_replication | **SUPPORTED** | replication salt: colony >=25/48, single <=8/48 and colony > single |
| H4_equal_budget | **SUPPORTED** | the single arm's row budget (300) is at least the colony's potential reads (100 rows x 3) |
| H5_external_review | **BLOCKED** | external review NOT OBTAINED |

## What the run shows

1. **Under one liar, the colony is correct where the single is not.** The 2-of-3 colony verifies
   **40/48** rules; the single reading only the liar verifies
   **0/48**. The exact McNemar p is **9.09e-13**.
2. **It replicates.** Fresh salts: **42/48** vs
   **0/48**, p = **2.27e-13**.
3. **The honest case is intact.** With honest oracles the colony is non-inferior
   (40 vs 41; 42 vs
   43): the colony does not break the easy case.
4. **The budget is equal by design.** The single arm may read 300 rows; the colony's potential is
   100 rows x 3 reads.

## What this supports, and what it does not

It supports **a governed collective being correct under Byzantine error at matched label cost** — a
scoped superorganism property: redundancy plus a quorum. It does **not** support general research
superiority: E155 (colonies vs single researchers) failed, and E79/E157 found no collective quality
gain on their tasks. The name is therefore granted **with the scope qualifier attached**, and the
history chapter records both E155's negative and E356's scoped positive.

## What this does not show

Constructed exact-DNF worlds; oracles are deterministic lie masks, not language models; the single arm
reads only the liar; both arms use the same E281 learner; the independent audit is a reference endpoint
with the truth known. One host, 0 model calls, engine source withheld, external reviewer **NOT
OBTAINED**; the standalone verifier recomputes the table, the name rule and the chain from the 384 raw
episodes.

## Evidence

The bundle carries the preregistration and freeze, both revealed salts, all 384 episodes,
the row chain, the manifest and the standalone verifier. AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL
