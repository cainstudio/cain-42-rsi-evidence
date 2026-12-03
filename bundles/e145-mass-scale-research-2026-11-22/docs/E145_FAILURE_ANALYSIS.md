# E145 Failure Analysis

CAIN-42 · FIRME AI CORPORATION · Evolution 145 · **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Contradicted hypotheses

* `e145_continual` (continual learning): mean effect -0.007958, W/L 8/32, reverse p 9.11e-05.
* `e145_revision` (model revision under contradictory evidence): mean effect -7.416528, W/L 2/38, reverse p 7.47e-10.

## Inconclusive or underpowered

* `e145_algorithm` (algorithm discovery): INCONCLUSIVE; mean 2.3125, W/L/T 17/10/13.
* `e145_composition` (compositional abstraction): INCONCLUSIVE; mean 0.01224, W/L/T 23/10/7.
* `e145_transfer` (transfer learning): INCONCLUSIVE; mean -0.008981, W/L/T 30/10/0.

## Effects that reverse on held-out cells

* `e145_revision`: held-out mean -0.306772, W/L 0/12.
* `e145_transfer`: held-out mean -3.598051, W/L 0/12.

## Rejected RSI candidates: 85 of 96

Each is listed with parent and child hidden scores in `artifacts/e145/rsi_candidates/lineages.json`.

## Failed units: 0


## Engineering failures found during E145

* Before preregistration, a tie-share check found three outcome metrics that tied on almost every instance (sorting networks, repair, planning at extreme budgets); they were made continuous before the plan was committed.
* The first kill drill happened to fire with no unit running, so it did not exercise in-flight work; it was repeated under load (2 units running, 0 completions after the kill).
* **Common-random-number deviation.** The plan says interactive noise is common-random-number noise per arm. In four families (hidden_goal, causal_intervene, bestarm, hypothesis) the query counter that keys the noise lives in the per-instance environment closure and is shared by all arms of that instance, so later arms draw different (still independent, identically distributed) noise than earlier arms. The comparison stays unbiased but is less paired than stated; no result in those families was re-analysed or re-run. This was found when the first same-code reproduction ran arms in a different order (105/120 exact; the 15 misses were all in bestarm, hidden_goal and causal_intervene). With the worker's arm order the reproduction is 120/120.
