# E334 — Final report: Buying Disjointness

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: DISJOINTNESS_PURCHASE_SUPPORTED.** E318 found that the four free certificates a learner
issues overlap heavily and left one question open: can more disjoint certificates be *built*, and
at what label price? E334 answers both.

| quantity | result |
|---|---|
| cells (2 salts x 2 grammars x 6 worlds x 2 panels) | **48** |
| captured families (two_decoy3, anchor wrong) | **24** |
| free4: disjoint pair / four disjoint | **95.8%** / **0.0%** (mean 2.083) |
| seq4: cells with 4 / at least 3 disjoint certificates | **100.0%** / 100% |
| fresh labels per added certificate | **22.3** |
| one-lie denial: free4 / free8 / seq4 | **57.3%** / **41.1%** / **25.0%** |
| hitting number: free4 / seq4 | **2.125** / **4.0** |
| model calls / API spend | **0 / $0.00** |

## Hypotheses

| Hypothesis | Verdict |
|---|---|
| H1_free_scarcity_replicates | **SUPPORTED** |
| H2_disjoint_construction | **SUPPORTED** |
| H3_label_price | **SUPPORTED** |
| H4_denial_beats_free4 | **SUPPORTED** |
| H5_denial_beats_free8_volume | **SUPPORTED** |
| H6_no_harm | **SUPPORTED** |
| H7_replication | **SUPPORTED** |
| H8_external_review | **BLOCKED** |

## What the run shows

1. **Scarcity replicates.** On fresh worlds, the four free certificates can be made disjoint in
   only a small sub-family: a pair in 95.8% of captured families, a triple rarely,
   never four (mean largest disjoint family 2.083). This is E318's finding on a
   new salt.
2. **Disjointness is buyable.** Constraining each new certificate to rows no earlier certificate
   used, and paying for fresh labels, reaches **four row-disjoint certificates in 100% of
   cells**. The price is **22.3 fresh labels per added certificate** — the
   claim itself needs no re-identification, so this is cheaper than four independent identifications.
3. **It is a real security gain.** One lie denies 57.3% of the free four and
   41.1% of eight free certificates, but only **25.0%** of the four
   bought disjoint certificates. The hitting number rises from **2.125** to
   **4.0**: an adversary must now spend four lies, not two.
4. **It is not merely volume.** Eight free certificates — twice the certificate count — still sit at
   41.1%, well above the bought family's 25.0%. The mechanism is the
   row-disjoint construction, not the number of certificates.
5. **No harm.** Every bought certificate certifies the anchor's exact rule; contamination per
   certificate is not worse than the free family.
6. **Replication** repeats the scarcity, denial and volume results on the second committed salt.

## What this does not show

The worlds are constructed exact-length DNF instances and the learner/certificate engines are the
E306 ones (pinned by SHA-256). The bought certificate is greedy-minimal, not guaranteed minimum. The
extra-label budget is a design parameter, not a measured deployment cost. The anchor claim may be a
decoy under the two_decoy3 panel; denial is measured on captured families and correctness is
reported separately. One host, 0 model calls, external reviewer NOT OBTAINED, engine source
withheld; the bundle verifier recomputes every hypothesis from the raw cells.

## Evidence

The bundle carries the preregistration and freeze (plus D1), both revealed salts, all 48
cells, the row chain, the manifest and the standalone verifier. AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL
