# The three Level-E claims under review

Each claim is bound to a sealed bundle. Check the bundle, then judge the claim. A seal proves the
record was re-verified at sealing time; it does not prove the claim is true.

## C1 — The powered test does not reach materiality (LEVX-1, OMEGA-000001447)

- Claim: at 2,100 paired units (12 lineages × 175 sealed families), the recursive arm beats the
  compute-matched control by **+0.0581** (95% CI +0.0300..+0.0862), which is **below the
  preregistered SESOI of 0.10**; it does not beat random (−0.0198), does not compound (gen5−gen2
  −0.0152) and loses retention (−0.3295).
- Check: recompute the four paired contrasts from the shipped rows; confirm the SESOI in the
  preregistration; confirm the CIs exclude 0 only where claimed.
- Falsifier: a recomputation where the recursive arm exceeds 0.10 with a CI excluding 0.

## C2 — The repair replicates but is not discovered (LER-1, OMEGA-000001534)

- Claim: six generations × 12 lineages × 2 salts: the supplied materiality gate inherits
  **7.67 / 6.83** true components against the frozen gate's **0.17 / 0.00**
  (SUPPLIED−FROZEN +7.50/+6.83, CONFIRMED); the two autonomous discovery arms reach
  **5.25 / 3.83** and **0.83 / 1.50**, both significantly below the supplied gate; the supplied gate
  is at or above the oracle; generation 6 − generation 1 is **+0.08**.
- Check: recompute the per-arm cumulative means and the paired contrasts from the rows; confirm the
  salt commitment and that the salts were revealed after the run.
- Falsifier: a recomputation where a discovery arm matches the supplied gate within 0.5, or where
  the repair does not replicate.

## C3 — Discovery is not identifiable and not economic (LER-2, OMEGA-000001539)

- Claim: a paired meta-screen over four SESOI-respecting gates peaks at **0.88** selection accuracy
  and never reaches 0.90; the best screen returns **2.07** true components per 10k evaluations
  against **2.73** for supplying the repair; accuracy *falls* as the meta-budget rises.
- Check: recompute the selection accuracy and the true-per-10k arithmetic from the rows.
- Falsifier: a meta-budget that reaches 0.90 accuracy and matches or beats 2.73.

## What would overturn the Level-E conclusion

Any of the three falsifiers above. The gate is deliberately simple: recompute the published rows,
compare with the preregistered rule, and state whether you agree.

## Limits you should hold us to

Constructed single-factor world; operator-declared gate library; 60-row observable proxy; one host;
no external reviewer before you; the engine source is withheld and the verifiers are record-level.
