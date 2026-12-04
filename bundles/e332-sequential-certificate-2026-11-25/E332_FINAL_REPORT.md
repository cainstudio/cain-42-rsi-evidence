# E332 — Final report: coherent lies in a sequential hypothesis class

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: SEQUENTIAL_CERTIFICATE_SOUNDNESS_SUPPORTED.**

The certificate line (E306, E310, E316, E317, E324) was propositional: a rule was a set of
literals. This study asks whether the same defence survives when the hypothesis is a **sequential
system** — a minimal DFA over {0,1} — which a learner can only pin down by resolving states with
long distinguishing suffixes. The rows that pin a state machine are few relative to the trace,
so this is the setting where uniform spot auditing should fail and a certificate-guided audit
should not.

## Design

Two committed salts; 2 DFA sizes (4 and 5 states) x 6 worlds per salt; 5 panels per world
(honest, one liar, coherent shallow decoy, coherent deep decoy, incoherent 5% shared flips) and 6
audit arms. Identification is judged over **every string of length <= 12**; the learner only sees
a seeded test pool plus its own membership queries. 120 runs, 720 arm decisions, 0 model calls,
$0 API.

* **Coherent lie:** A and B answer a one-edit decoy on every string, C is truthful. The 2-of-3
  majority is the decoy on every string, so the learner's entire information is the decoy.
* **Certificate:** the final observation-table rows the learner relied on (every `s+e` and
  `s+a+e` for the table's prefixes and suffixes).
* **Anchor:** a truthful verifier asked only about the rows an arm chooses. It is honest by
  construction: a conditional soundness argument, not a deployment claim.

## Measured

| quantity | primary | replication |
|---|---|---|
| honest identification exact | 12/12 | 12/12 |
| coherent runs where the learner returned the decoy | 24/24 | 24/24 |
| coherent wrong rules accepted with no audit (`NONE`) | 24/24 | 24/24 |
| coherent wrong rules rejected by the certificate (`CERT`) | 24/24 | 24/24 |
| **CERT false accepts, all runs** | **0/60** | **0/60** |
| half a certificate accepted a wrong rule | 12/24 | 12/24 |
| five-row spot audit accepted a wrong rule | 15/24 | 13/24 |
| cost-matched random audit missed the lie | 4/24 | 6/24 |
| mean certificate rows / trace rows | 26.979 / 305.5 | 26.333 / 306.667 |
| mean corrupted rows in the trace | 44.083 | 42.017 |
| incoherent runs that failed closed | 12/12 | 12/12 |

## Hypotheses

| Hypothesis | Verdict |
|---|---|
| H1_honest_exact | **SUPPORTED** |
| H2_coherent_fooled | **SUPPORTED** |
| H3_certificate_sound | **SUPPORTED** |
| H4_partial_certificate_unsound | **SUPPORTED** |
| H5_spot_audit_unsound | **SUPPORTED** |
| H6_certificate_cheaper | **SUPPORTED** |
| H7_replication | **SUPPORTED** |
| H8 external review | BLOCKED |

## What the run shows

1. **A coherent two-of-three lie is invisible at identification time.** The learner returns the
   decoy exactly in 24/24 primary runs. No amount of learning fixes
   this: the panel's answers are a consistent state machine.
2. **The observation-table certificate is sound.** Across all 60 primary runs the truthful
   audit of the certificate accepted **0** wrong rules and rejected
   24/24 coherent lies. Every wrong rule it rejected carried a
   certificate row on which the panel disagreed with the truth.
3. **Partial verification is unsound.** Auditing half the certificate accepted
   12/24 wrong rules.
4. **Spot auditing is unsound in a sequential class.** Five random trace rows accepted
   15/24 wrong rules (7/12 of the
   deep decoys); a cost-matched random audit the size of the certificate still missed
   4/24. Coherent corruption is concentrated in a few
   distinguishing rows (mean 44.083 of 305.5 traced rows), which
   is precisely what the certificate targets.
5. **Incoherent noise is a different failure.** With a shared 5% flip set the learner cannot close
   a consistent table (12/12 fail closed) rather than accept a
   confident wrong machine. Noise costs liveness; coherence costs truth.
6. **The certificate is much cheaper than a full-trace audit**: 26.979 rows versus
   305.5.

## Evidence

Signed bundle `e332-sequential-certificate-2026-11-25` · standalone verifier
`verify_e332_offline.py` (recomputes every headline number and the certificate witness from the
rows) · tamper suite · SHA-256 claim chain · OMEGA seal.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
