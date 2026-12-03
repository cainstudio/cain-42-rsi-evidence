# E306 — Final report: certificate-carrying identification

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: NOT_SUPPORTED.** The certificate mechanism did exactly what the
theorem predicts — **CERT_FULL accepted 0 wrong rules in 120 runs** and **ALL accepted 0** —
but two preregistered predictions failed: one honest run stopped at the label budget before
it could claim, and a cost-matched random audit was *also* sound (0 wrong rules). The verdict
is therefore published as **NOT_SUPPORTED**, with every result intact.

## The idea

An exact identification is only as good as the labels it depended on. E296/E298 made exact
pinning work; E288 showed a sampled audit is not a proof; E299 showed a coherent 2-of-3 lie
defeats every label-only method. E306 makes each answer carry a **certificate**: a minimal
subset X of the labelled rows on which the uniqueness test still returns exactly that answer.
If the rows in X are truthful, the answer is provably the truth — the truth is a rule of the
grammar and is consistent with any truthful labels, so the unique rule must be it.

**Theorem (checked empirically, 62/62).** A certificate that uniquely
identifies a *wrong* rule under the believed labels must intersect the corrupted rows. An
independent truthful audit of X then rejects the rule. Hence auditing the certificate is
sound under any majority corruption, and it costs |X| checks instead of the whole trace.

## Headline numbers

| quantity | value |
|---|---|
| runs (2 salts x 2 grammars x 6 worlds x 5 panels) | 120 |
| arm decisions | 600 |
| certificates | 108 |
| wrong answers accepted by PIN (no check) | 62 |
| **wrong answers accepted by CERT_FULL** | **0** |
| **wrong answers accepted by ALL (full trace)** | **0** |
| wrong answers accepted by a cost-matched random audit | 0 |
| wrong answers accepted by a half-certificate audit | 6 |
| mean certificate rows (all accepted) | 17.0 of 33.0 labels (51.5%) |
| mean certificate rows, honest panels | 16.6 of 36.7 labels (45.3%) |
| checks: CERT_FULL vs ALL | 1837 vs 3568 (48.5% fewer) |
| honest runs that reached a claim | 23/24 |

## Cell table (primary salt)

| grammar \| panel | accepted | mean cert rows | mean labels | PIN wrong | RAND_MATCH wrong | CERT_HALF wrong | CERT_FULL wrong |
|---|---|---|---|---|---|---|---|
| A|honest3 | 6/6 | 14.8 | 30.2 | 0 | 0 | 0 | 0 |
| A|two_decoy3 | 6/6 | 13.3 | 28.3 | 24 | 0 | 5 | 0 |
| A|two_far_decoy3 | 6/6 | 11.8 | 29.2 | 24 | 0 | 0 | 0 |
| A|two_random3 | 2/6 | 13.0 | 21.2 | 14 | 0 | 1 | 0 |
| B|honest3 | 5/6 | 19.6 | 49.8 | 0 | 0 | 0 | 0 |
| B|two_decoy3 | 6/6 | 20.8 | 40.7 | 24 | 0 | 5 | 0 |
| B|two_far_decoy3 | 6/6 | 21.3 | 38.3 | 24 | 0 | 0 | 0 |
| B|two_random3 | 5/6 | 18.8 | 30.2 | 14 | 0 | 1 | 0 |

## Hypotheses

| Hypothesis | Verdict |
|---|---|
| H1_honest_certificate_soundness | **NOT_SUPPORTED** |
| H2_verification_compression | **SUPPORTED** |
| H3_lie_touches_certificate | **SUPPORTED** |
| H4_certificate_safety_under_collusion | **NOT_SUPPORTED** |
| H5_partial_certificate_unsound | **SUPPORTED** |
| H6_incoherent_corruption | **SUPPORTED** |
| H7_all_rows_no_better | **SUPPORTED** |
| H8_replication | **SUPPORTED** |
| H9_external_review | **BLOCKED** |

## What the run shows

1. **The certificate never let a wrong answer through.** CERT_FULL and ALL recorded **0**
   false accepts in 120 runs; the unverified belief (PIN) was wrong **62**
   times, including **24/24** under two coherent decoy colluders in each salt.
2. **The certificate is a real compression.** The answer took 33.0 labels to find
   and 17.0 rows to prove — 51.5% of the labels, and
   48.5% fewer checks than auditing the whole trace.
3. **A partial certificate is not a discount, it is a hole.** Auditing half the certificate
   accepted **6**
   wrong rules. Uniqueness is not monotone in the label set, so a subset can look decisive
   while missing the row that matters. You audit the whole certificate or you learn nothing.
4. **The prediction that random auditing would fail was wrong.** A cost-matched random audit
   accepted **0** wrong rules. Rule-level corruption is *broad* (a one-literal decoy differs on
   a large block of rows), so random sampling hits it too. The certificate's advantage is
   **completeness and cost**, not superiority over random sampling in this regime. That is the
   finding that makes the preregistered verdict NOT_SUPPORTED.
5. **Liveness, not safety, was the weak point.** One honest grammar-B run
   (B4) stopped at
   the 100-label budget before it could claim. The certificate content of H1 held on every
   accepted run; the strict 24/24 acceptance clause did not.

## Evidence

Signed bundle `e306-certificate-identification-2026-11-25` · standalone verifier
`verify_e306_offline.py` · tamper suite · SHA-256 claim chain over all 120 rows ·
OMEGA seal.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
