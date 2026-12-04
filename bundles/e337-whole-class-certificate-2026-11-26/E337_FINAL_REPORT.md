# E337 — Final report: whole-class certificates

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: WHOLE_CLASS_CERTIFICATE_SUPPORTED.**

E332 and E333 audited an accepted sequential rule on a set of rows. E333 proved that a
transition-closed certificate is sound because it covers the class, but it never measured the
whole class, and it left the minimum open. E337 makes the class explicit — **57,068
minimal DFAs with at most four states** — and asks how large a certificate must be to rule out every
wrong language in it, and what happens when the certificate is fitted only to the adversary a
learner happened to see.

## Design

Two committed salts × 6 minimal 4-state DFAs. Rows are all strings of length ≤ 8 (511 rows); the run
asserts that every one of the 57,067 wrong languages differs from the
truth within that horizon. Certificates are always built from the accepted rule, never from the truth.
Per world: an honest run and two coherent one-edit decoy runs.

| arm | what it is |
|---|---|
| TABLE | the honest run's observation table |
| STATE_ONLY | access strings × distinguishing suffixes (E333) |
| CLOSED | STATE_ONLY + every `access.a.w` (E333 canonical) |
| TRACE | every queried row |
| RAND | size-matched random queried rows |
| **GREEDY** | **greedy hitting set over every wrong language in the class** |
| EXACT | time-boxed ILP on inclusion-minimal difference sets (descriptive) |
| SAMPLE_ONE | greedy hitting set over all one-edit decoys of the accepted rule |
| SAMPLE_RAND | greedy hitting set over 40 random minimal DFAs per size 3..6 |

## Measured (primary / replication)

| quantity | primary | replication |
|---|---|---|
| worlds | 6 | 6 |
| mean GREEDY rows | **8.0** | **7.833** |
| mean CLOSED rows | 17.333 | 18.167 |
| mean STATE_ONLY rows | 8.167 | 8.5 |
| mean TABLE rows | 22.5 | 19.667 |
| mean TRACE rows | 303.833 | 304.0 |
| GREEDY uncovered class languages | **0 worlds** | **0 worlds** |
| STATE_ONLY uncovered worlds | 6 | 6 |
| SAMPLE_ONE uncovered worlds | **6** | **6** |
| SAMPLE_ONE missed languages (total) | **55,972** | **49,735** |
| GREEDY rejects both coherent decoys | 6/6 | 6/6 |
| exact ILP closed (descriptive) | 0/6 | 0/6 |

## Hypotheses

| Hypothesis | Verdict |
|---|---|
| H1_class_certificate_sound | **SUPPORTED** |
| H2_class_certificate_compact | **SUPPORTED** |
| H3_sample_fitted_unsound | **SUPPORTED** |
| H4_tractable | **SUPPORTED** |
| H5_replication | **SUPPORTED** |
| H6_external_review | **BLOCKED** |
| EXPLORATORY_exact_attempt | **DESCRIPTIVE** |

## What the run shows

1. **A certificate is a class statement, not a decoy statement.** The observed-adversary certificate
   (SAMPLE_ONE) rejected both coherent decoys in most worlds and still left
   **55,972** wrong languages in the class untouched on the primary salt.
   The same is true of a size-matched random audit on some worlds: rejecting the adversary you tested
   is not the same as ruling out the class.
2. **Class coverage is cheaper than state separation.** The class certificate averages
   **8.0** rows against **17.333** for the canonical
   transition closure and **22.5** for the observation table. It does not need
   to distinguish states; it needs to hit every wrong language, and many wrong languages differ on
   the same few rows.
3. **The certificate witnesses the observed decoys too.** GREEDY rejected both coherent one-edit
   decoys in **6/6** primary worlds, because the truth is in
   the class and a wrong accepted rule must disagree somewhere on a class-sound certificate.
4. **State separation alone is not soundness.** STATE_ONLY is the smallest canonical certificate
   (8.167 rows) and leaves wrong class languages uncovered in
   **6** primary worlds, yet it rejects the designed one-edit decoys.
   The failure is invisible to the adversary sample and visible to the class.
5. **The exact attempt is reported, not claimed.** The ILP on the inclusion-minimal difference sets
   did not close inside the time box (0/6 primary); the run falls back
   to the verified greedy certificate and marks it unproven. No optimality claim is made.
6. **Replication** repeats the class soundness, the compactness and the sample-fitted gap on the
   second committed salt.

## Practical rule

Do not certify a rule by the adversaries you happened to test. Certify it against the declared class:
build the certificate as a hitting set over every wrong language, and verify that no wrong language
agrees on every certificate row. The class certificate can be much smaller than the textbook
characterizing set, but only if the class is named.

## What this does not show

The worlds are constructed 4-state DFAs and the horizon is 8; soundness is relative to machines with
at most 4 states. A 5-state machine can agree on every row. The class certificate is greedy, verified
sound, not proven minimum; the exact attempt is descriptive. String length, query difficulty, latency
and money are unpriced. The truthful anchor is honest by construction. One host, 0 model calls,
external reviewer **NOT OBTAINED**, engine source withheld; the standalone verifier recomputes every
headline number from the raw worlds, certificates and sample specs.

## Evidence

Signed bundle `e337-whole-class-certificate-2026-11-26` · standalone verifier
`verify_e337_offline.py` (re-enumerates the 57,068-language class, rechecks every coverage count and
every decoy audit) · tamper suite · SHA-256 row chain · OMEGA seal.

AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL
