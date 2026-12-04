# E333 — Final report: which ingredient makes a sequential certificate sound?

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: TRANSITION_CLOSURE_CERTIFICATE_SUPPORTED.**

E332 showed the observation-table certificate is sound at about 27 rows. This study asks whether a
canonical, learner-side certificate can be smaller — and separates two candidate ingredients:
**separating the states** (the textbook characterizing set) and **pinning the transitions** (adding
every `access.a.w` row).

## Theory

Let the truth be a minimal DFA with n states, and let a certificate contain an access string per
state, a shortest suffix separating every state pair, and every `access.a.w` row. Any DFA with at
most n states that agrees with the truth on the certificate is isomorphic to the truth: the access
strings are pairwise distinguished, so they must land on distinct states, and the transition rows
force the transition function. Therefore a wrong accepted rule must disagree with the truth on some
certificate row, and a truthful audit rejects it.

Drop the `access.a.w` rows and the argument fails: the states are separated, but a wrong machine can
agree on every remaining row and differ on a transition. That is the hypothesis this study tests.

## Measured

| quantity | primary | replication |
|---|---|---|
| TABLE: false accepts / decoys rejected | 0 / 24 of 24 | 0 / 24 of 24 |
| **CLOSED: false accepts / decoys rejected** | **0 / 24 of 24** | **0 / 24 of 24** |
| STATE_ONLY: false accepts / rejected | 21 / 3 | 21 / 3 |
| one-row, in-sample rejected | 12/12 | 12/12 |
| one-row, held out to B | 2/12 | 3/12 |
| mean rows: STATE_ONLY / CLOSED / TABLE / TRACE | 9.917 / 22.167 / 31.5 / 308.389 | 9.833 / 21.25 / 26.167 / 306.167 |
| CLOSED coverage: one-edit / <=n states | 260/260 / 1200/1200 | 284/284 / 1200/1200 |
| CLOSED coverage: >n states (descriptive) | 720/720 | 720/720 |

## Hypotheses

| Hypothesis | Verdict |
|---|---|
| H1_table_sound | **SUPPORTED** |
| H2_closed_sound | **SUPPORTED** |
| H3_closed_smaller | **SUPPORTED** |
| H4_state_only_unsound | **SUPPORTED** |
| H5_onerow_overfits | **SUPPORTED** |
| H6_cost_order | **SUPPORTED** |
| H7_replication | **SUPPORTED** |
| H8 external review | BLOCKED |

## What the run shows

1. **State distinguishability is not soundness.** The textbook characterizing set is the smallest
   certificate (9.917 rows) and accepts 21 of 24
   coherent wrong rules. Separating the states does not pin the transition function.
2. **Transition closure restores soundness.** Adding `access.a.w` rows gives 22.167 rows
   with **zero** false accepts, and the truthful CLOSED certificate rejects every one-edit decoy and
   every random minimal DFA with at most n states in this sample.
3. **It is smaller than the observation table** (22.167 vs 31.5 rows on
   average) and far smaller than the full trace (308.389).
4. **A certificate fitted to the adversary does not transfer.** The shortest row that contradicts
   decoy A is one row and rejects A every time; held out to a different decoy B it rejects only
   2/12 (replication 3/12).
5. **The certificate is not always smaller than the run's own table**: the table is already tight
   for some worlds. The claim is a smaller *canonical* certificate on average, not a per-run minimum.

## Practical rule

A sequential certificate must cover the hypothesis class, not merely distinguish the states. Audit
the access strings, the distinguishing suffixes **and every one-step transition row**; do not shrink
to a state-only set and do not fit a certificate to the one adversary you happened to see.

## Evidence

Signed bundle `e333-transition-closure-2026-11-25` · standalone verifier `verify_e333_offline.py`
(recomputes every headline number, the coverage masks and the certificate witness from the rows) ·
tamper suite · SHA-256 claim chain · OMEGA seal.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
