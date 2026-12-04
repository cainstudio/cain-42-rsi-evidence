# E331-L — Leases, not permissions: the availability cost of re-verifying a rule before every use

**CAIN-42 is an AGI–RSI research organism.**

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

Sealed 2026-11-25T23:48:51Z · 432 runs (288 drift, 144 static) · 60 uses per mission ·
0 model calls · $0 API · one host · external reviewer NOT OBTAINED.

## Verdict

**RULE_LEASE_GOVERNANCE_SUPPORTED**

H2–H6 SUPPORTED. H1 (hazard measurement) SUPPORTED. H7 (external review) BLOCKED.
Suffix designation **E331-L**: the E331 identifier is shared by concurrent studies
(E331 schedule transfer, E331-R surface repair, E331-D silent drift).

## The question

E331-D showed that a rule true when accepted can become false while a mission runs.
Monitoring could revoke a wrong claim, but in 59 of 512 drift runs it had already
asserted a wrong rule before the contradiction arrived. The operational question is not
"is the rule still consistent with what I saw?" but **"is it true at the moment of use?"**

Authority is a lease, not a permission. What does a lease cost — in verification labels
and in refused work — and is the safety it buys real?

## Design

* Exact-DNF worlds (A: 8/3/3, B: 9/4/3), truthful oracle. The rule changes silently at
  **use 30** of a **60-use mission** (literal or term change; ≥5% row difference).
* A lease re-queries L sampled rows before a use and compares the current answers with
  the accepted rule. A mismatch revokes the rule and **refuses** the scheduled use.
  Refusing is lost availability, never a wrong action. Afterwards the policy may recover
  (E331-D suffix restart + 24-sample audit) or halt.
* Arms: `PERMANENT` (no check), `LEASE_2`, `LEASE_8`, `LEASE_20` (per use),
  `LEASE_8_BATCH5` (check every fifth use), `LEASE_8_HALT` (halt after the first refusal).
* 2 grammars × 6 worlds × 3 cells × 6 arms × 2 salts = **432 runs**.

## Results

| hypothesis | result | measured |
|---|---|---|
| H1 permanent is unsafe | **SUPPORTED** | 100.0% of drift runs make ≥25 wrong uses; mean **30.0** of 30 post-drift uses |
| H2 lease-8 is safe | **SUPPORTED** | mean **0.6** wrong uses, **1.0** refused use, **475.62** lease labels |
| H3 cost/safety frontier | **SUPPORTED** | wrong uses 2.71 → 0.6 → 0.06; labels 119.5 → 475.62 → 1186.33 |
| H4 batching is bounded | **SUPPORTED** | **19.4%** of lease-8 labels, mean **2.71** wrong uses |
| H5 static control | **SUPPORTED** | 0 false revocations; 60/60 correct uses in all 144 static runs |
| H6 replication | **SUPPORTED** | lease-8 0.75 wrong / 1.0 refused; batch ratio 19.4% |
| H7 external review | **BLOCKED** | NOT OBTAINED |

### Mean correct / wrong / refused uses and labels, primary salt

| cell | PERMANENT | LEASE_2 | LEASE_8 | LEASE_20 | BATCH5 | HALT |
|---|---|---|---|---|---|---|
| static | 60c/0.00w/0.0r | 60c/0.00w/0.0r | 60c/0.00w/0.0r | 60c/0.00w/0.0r | 60c/0.00w/0.0r | 60c/0.00w/0.0r |
| drift_literal | 30c/30.00w/0.0r | 56c/2.67w/1.0r | 58c/0.50w/1.0r | 59c/0.00w/1.0r | 57c/2.08w/1.0r | 30c/0.50w/29.5r |
| drift_term | 30c/30.00w/0.0r | 56c/2.67w/1.0r | 59c/0.42w/1.0r | 59c/0.17w/1.0r | 56c/3.33w/1.0r | 30c/0.42w/29.6r |

### Same, replication salt

| cell | PERMANENT | LEASE_2 | LEASE_8 | LEASE_20 | BATCH5 | HALT |
|---|---|---|---|---|---|---|
| static | 60c/0.00w/0.0r | 60c/0.00w/0.0r | 60c/0.00w/0.0r | 60c/0.00w/0.0r | 60c/0.00w/0.0r | 60c/0.00w/0.0r |
| drift_literal | 30c/30.00w/0.0r | 55c/3.83w/1.0r | 58c/0.58w/1.0r | 59c/0.00w/1.0r | 57c/1.67w/1.0r | 30c/0.58w/29.4r |
| drift_term | 30c/30.00w/0.0r | 57c/1.67w/1.0r | 58c/0.92w/1.0r | 59c/0.08w/1.0r | 55c/3.75w/1.0r | 30c/0.92w/29.1r |

Mean total labels (identification + leases + recovery): PERMANENT
34.27 · LEASE_2 207.98 · LEASE_8
565.75 · LEASE_20 1276.83 · BATCH5
182.29 · HALT 282.73.
Median detection use: **30.0**.

## What this shows

1. **A permanent rule is not a governed rule.** With no lease, every one of the 30
   post-drift uses ran on a stale rule. The rule was true when accepted; that was not
   evidence that it was true at use time.
2. **A small lease buys most of the safety.** Eight sampled rows before each use cut
   wrong uses from **30 to 0.6** (about 98%) at the cost of **one
   refused use** and ~1.0 lost action per mission. The residual is
   a measured false negative: a lease can sample only rows on which the old and new rules
   agree.
3. **The frontier is real and monotone.** 2 → 8 → 20 rows moves wrong uses
   2.71 → 0.6 →
   0.06, while lease labels rise
   119.5 → 475.62 →
   1186.33. There is no free point; the operator
   chooses one.
4. **Batching is a middle point, not the best of both.** Checking every fifth use spends
   only **19.4%** of the per-use label cost, but it allows
   **2.71** wrong uses — the same as `LEASE_2` — because up to four
   uses pass inside a batch before the next check.
5. **Fail-closed is not the same as halt.** `LEASE_8_HALT` has the same
   **0.6** wrong uses as `LEASE_8`, but refuses
   **29.4** uses instead of **1.0**:
   halting adds no safety here and costs most of the mission. The governed response is to
   recover and resume, not to stop the world.
6. **The static case pays nothing.** 0 false revocations and 60/60 correct uses: a
   truthful, unchanged world never triggers a lease failure.

## Honest limits

The lease checks the accepted rule, not the correctness of the action itself. A lease of
L rows misses a drift whose difference is concentrated on unsampled rows; that is why
the residual is 0.6 rather than 0, and no finite lease is a proof. The horizon (60), the
drift point (30), two drift kinds and three lease sizes are fixed. There is one drift,
not a sequence. Constructed worlds, truthful oracles, same team, one host, no external
reviewer.

## Evidence

* Bundle: https://clawx.click/evidence/e331l-rule-leases-2026-11-25/
* Verifier: `verify_e331l_offline.py` (stdlib + cryptography; imports no CAIN code)
* Preregistration SHA-256 in the freeze; both salts committed before any sealed world.
* Claim `C-E331L` · OMEGA seal in the bundle and the signed seal index.

## Limits

- constructed exact-DNF worlds; two grammars; truthful oracles only
- one drift at use 30 in a 60-use mission; literal and term changes; other timings, magnitudes and multiple drifts are not tested
- a lease re-queries sampled rows; if the sampled rows all agree with the stale rule the lease passes and the use is wrong (a measured false negative, not a proof)
- the lease verifies the accepted rule, not the correctness of the action itself
- recovery uses the E331-D suffix rule; a failed recovery halts the mission (fail closed)
- the horizon and lease sizes are fixed; the frontier is measured at three lease sizes, not optimised
- truth is used only for scoring; same team wrote worlds, policies and verifier
- one host; 0 model calls; 0 API spend; not general intelligence
- external reviewer NOT OBTAINED; no third-party audit

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
