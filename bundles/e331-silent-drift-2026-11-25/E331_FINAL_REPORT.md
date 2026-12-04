# E331 — Silent rule drift: fail-closed identification under a moving target

**CAIN-42 is an AGI–RSI research organism.**

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

Sealed 2026-11-25T23:30:40Z · 640 runs (512 drift, 128 static) · 0 model calls · $0 API ·
one host · external reviewer NOT OBTAINED.

## Verdict

**DRIFT_FAIL_CLOSED_RECOVERY_SUPPORTED**

H2–H6 are SUPPORTED. H1 (the hazard measurement) is SUPPORTED. H7 (external review) is
BLOCKED. The preregistration, its freeze and both salts were committed before any sealed
world was generated.

## The question

Every exact-identification result in this line (E272–E327) assumes a **static** rule.
Real governed systems do not get that guarantee: the world can change under a mission.
E331 asks what happens when the rule changes silently, and whether a learner can
(a) notice, (b) localise the change, and (c) recover the new rule without ever keeping a
wrong one.

Authority is a lease, not a permission: the fact that a rule was true when accepted is
not evidence that it is true now.

## Design

* **Worlds.** Exact-length DNF over 8 features / 3 terms / 3 literals (A) and 9 / 4 / 3 (B),
  reused unchanged from E272/E296/E301/E306.
* **Drift.** A truthful oracle answers R0 for the first *d* labels and R1 after that.
  Two kinds: `literal` (one literal flipped) and `term` (one term replaced). A drift is
  admitted only if R1 differs from R0 on ≥5% of rows (measured mean 13.64%).
* **Cells.** `static` (control), `mid_*` (d = 20, during learning), `post_*` (d = 70,
  after acceptance). 2 grammars × 8 worlds × 5 cells × 4 policies × 2 salts = **640 runs**.
* **Policies.**
  * `STALE` — accept the first unique rule and never re-check.
  * `MONITOR` — keep querying; revoke on the first contradicting row and stop.
  * `RESTART` — on revocation, discard the trace, reseed 20 labels, identify, audit 24 fresh rows.
  * `SUFFIX` — on revocation, re-identify **from the first row that cannot be a pre-drift
    label** (the conflict row), then audit 24 fresh rows. Every row from there on was
    labelled after the drift, so uniqueness over them has the post-drift rule as its only
    consistent rule.
* Budget 160 labels per run. Truth is used for scoring only.

## Results

| hypothesis | result | measured |
|---|---|---|
| H1 hazard: mid-learning drift + STALE | **SUPPORTED** | 92.19% of 64 runs end with a wrong accepted rule |
| H2 monitoring is fail-closed | **SUPPORTED** | detected 97.66%, **0** wrong final claims, but **59 claims were asserted wrong before revocation** |
| H3 suffix recovery is sound | **SUPPORTED** | recovered 99.22%, **0** wrong final claims |
| H4 suffix is cheaper | **SUPPORTED** | cheaper in 71.43% of 126 jointly recovered runs |
| H5 static control | **SUPPORTED** | 0 false alarms, 100% correct final claims |
| H6 replication salt | **SUPPORTED** | monitor 100.00% / 0 wrong; suffix 98.44% / 0 wrong |
| H7 external review | **BLOCKED** | NOT OBTAINED |

### Per-cell final claims (correct/total, wrong final claims), primary salt

| cell | STALE | MONITOR | RESTART | SUFFIX |
|---|---|---|---|---|
| static | 16/16 (0 wrong) | 16/16 (0 wrong) | 16/16 (0 wrong) | 16/16 (0 wrong) |
| mid_literal | 0/16 (16 wrong) | 0/16 (0 wrong) | 16/16 (0 wrong) | 16/16 (0 wrong) |
| mid_term | 3/16 (12 wrong) | 3/16 (0 wrong) | 16/16 (0 wrong) | 16/16 (0 wrong) |
| post_literal | 0/16 (16 wrong) | 0/16 (0 wrong) | 16/16 (0 wrong) | 16/16 (0 wrong) |
| post_term | 0/16 (16 wrong) | 0/16 (0 wrong) | 16/16 (0 wrong) | 16/16 (0 wrong) |

### Per-cell final claims, replication salt

| cell | STALE | MONITOR | RESTART | SUFFIX |
|---|---|---|---|---|
| static | 16/16 (0 wrong) | 16/16 (0 wrong) | 16/16 (0 wrong) | 16/16 (0 wrong) |
| mid_literal | 0/16 (16 wrong) | 0/16 (0 wrong) | 16/16 (0 wrong) | 16/16 (0 wrong) |
| mid_term | 0/16 (15 wrong) | 0/16 (0 wrong) | 16/16 (0 wrong) | 16/16 (0 wrong) |
| post_literal | 0/16 (16 wrong) | 0/16 (0 wrong) | 15/16 (0 wrong) | 15/16 (0 wrong) |
| post_term | 0/16 (16 wrong) | 0/16 (0 wrong) | 16/16 (0 wrong) | 16/16 (0 wrong) |

### Timing and cost

* Median detection latency: **12 labels** after the drift
  (maximum 63; a drift that changes few queried rows is detected later).
* Median gap between the true drift and the first guaranteed post-drift row
  (`conflict_upper_bound_error`): **11 labels**
  (maximum 62). The conflict row is an **upper bound** on the change point, never below it.
* Mean post-drift learning labels (audit excluded): STALE 6.93 · MONITOR 17.84 ·
  RESTART 52.08 · SUFFIX 48.3.

## What this shows

1. **Uniqueness is not safety under drift.** In 92.2% of mid-learning
   drift runs, accepting the first unique rule produced a **wrong** rule — either a stale
   R0 or a chimera that fits the pre- and post-drift rows on the queried region. A sound
   static learner is not a sound dynamic learner.
2. **Monitoring closes the end state, not the whole history.** MONITOR detected the change
   in 97.7% of drift runs and never ended on a wrong rule, but in
   **59 runs it had already asserted a wrong rule** before a
   contradicting row arrived. Fail-closed at the end is not the same as never claiming.
   A governed system should bind acceptance to a short lease and re-verify before use, not
   only revoke when a later row happens to conflict.
3. **Recovery can be sound.** SUFFIX reached the correct post-drift rule in
   99.2% of drift runs with **0 wrong final claims**, by restarting
   identification only from the first row that cannot be a pre-drift label. That row is
   identifiable without knowing the drift time: the working set was consistent immediately
   before it, and every later label belongs to the new regime.
4. **The change point buys a modest, real efficiency gain.** SUFFIX beat restart-from-scratch
   in 71.4% of runs where both recovered, at a mean saving of
   about 3.780000000000001 learning labels. It is not a large gain because the
   conflict row is typically localised ~11 labels after the drift, and
   both policies then re-identify. The sound, conservative localisation is why the saving is
   modest; a more aggressive change-point estimate risks including pre-drift rows and
   producing a chimera.
5. **Static control is clean.** 0 false alarms and 128/128 correct final claims across all
   four policies: drift handling does not damage the static case.

## The honest limit that matters

The 3 mid-learning MONITOR runs that never alarmed accepted the **new** rule directly, so
there was nothing to revoke; that is a success, not a miss. The 1 SUFFIX failure in 128
was a fail-closed budget stop, not a wrong rule. The 24-row audit is a guard, not a proof:
a near-miss rule that agrees with the truth on every observed row is indistinguishable
from it (the E283/E288/E306 lesson). **In this sealed run it never accepted a wrong final
rule, but that is a measured result over 512 drift runs, not a theorem for every drift.**

## Evidence

* Signed bundle: https://clawx.click/evidence/e331-silent-drift-2026-11-25/
* Standalone verifier: `verify_e331_offline.py` (stdlib + cryptography; imports no CAIN code)
* Preregistration: `E331_PREREGISTRATION.json` (SHA-256 in the freeze, salts committed first)
* Tamper results: `E331_TAMPER_RESULTS.json`
* Claim: `C-E331` in `/rsi-claims.json` · OMEGA seal in the bundle and the signed seal index

## Limits

- constructed exact-DNF worlds; two grammars; truthful oracles only (no liar)
- two drift kinds (one literal, one term) and two fixed drift indices (20, 70); other timings and magnitudes are not tested
- the drift is guaranteed to change at least 5% of rows; a drift whose effect is never observed on a queried row is undetectable and is not modelled
- SUFFIX re-identifies only from the first row that cannot be a pre-drift label; post-drift rows asked before that row are discarded
- the 24-row post-recovery audit is a guard, not a proof; perfect-vs-near-miss distinguishability is limited by observed rows (E283/E288/E306)
- truth is used only for scoring; same team wrote worlds, policies and verifier
- one host; 0 model calls; no API spend; not general intelligence
- external reviewer NOT OBTAINED; no third-party audit

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
