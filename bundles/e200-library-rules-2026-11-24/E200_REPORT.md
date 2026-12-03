# E200 — which library rule works?

AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL

Two changes to the learner passed on both salts and are adopted for this constructed substrate only: removing the validation gate (29.7% to 33.2% and 27.1% to 34.9% of sealed tasks) and keeping up to 16 solutions per generation (32.6% and 32.0%). The no-gate learner improved in five consecutive generations on both salts; it skips the validation search the gated learner performs (compute not measured). Utility-ranked subsequences were much worse than keeping whole solutions and no better than random subsequences, so that rule is rejected on this substrate. The hypotheses were written after one trial domain. About two thirds of the sealed tasks remain unsolved.

- H1 (whole8_nogate final > whole8 final): SUPPORTED
- H2 (whole16 final > whole8 final): SUPPORTED
- H3 (utility8 final > whole8 final): NOT_SUPPORTED
- H4 (whole8 final > random8 final): SUPPORTED
- H5 (if H1 is SUPPORTED: nogate steps, >=3 consecutive with Holm p<0.05 over 5 steps): SUPPORTED

## Means (share of sealed tasks solved, G0..G5)
- main whole8: [0.019, 0.103, 0.152, 0.211, 0.248, 0.297]; mean library 41.0
- main whole16: [0.019, 0.109, 0.171, 0.242, 0.279, 0.326]; mean library 45.5
- main utility8: [0.019, 0.085, 0.094, 0.108, 0.106, 0.11]; mean library 23.8
- main random8: [0.019, 0.074, 0.093, 0.106, 0.115, 0.145]; mean library 36.9
- main whole8_nogate: [0.019, 0.108, 0.155, 0.232, 0.278, 0.332]; mean library 47.0
- rep whole8: [0.033, 0.101, 0.151, 0.188, 0.231, 0.271]; mean library 37.9
- rep whole16: [0.033, 0.105, 0.164, 0.206, 0.264, 0.32]; mean library 42.7
- rep utility8: [0.033, 0.066, 0.08, 0.085, 0.097, 0.111]; mean library 24.5
- rep random8: [0.033, 0.064, 0.084, 0.094, 0.106, 0.127]; mean library 33.7
- rep whole8_nogate: [0.033, 0.108, 0.174, 0.225, 0.291, 0.349]; mean library 48.5

## Limits
- One smoke domain on a throwaway salt: nogate 14, whole16 11, whole8 10, utility8 6, random8 1 of 40. H1, H2 and H4 were written after seeing it; n=1.
- nogate performs no validation evaluations, so it uses LESS total compute than the gated arms
- learning compute is not matched across arms and per-task search is equal
- planted reusable concepts; 24 domains; same team; $0; one host; no external review
- Do not read this as gates being harmful: here the library only appends and development tasks come from the same family, and the gate rejected 18% (main) and 28% (replication) of generations; where a bad change can hurt, E145 showed the opposite.
- Exploratory: the no-gate gain correlates with extra library entries (r 0.71 and 0.64 across domains), so it may be library growth.
- Independent same-team recompute by another session: 78/78 values match (salts not checked by it).
- The gain over the current rule is small in points (3.5 and 7.8 for no gate; 2.9 and 4.9 for 16 per generation) and the main-salt H1 and H2 pass only narrowly (Holm p 0.023 and 0.040).
- Removing the gate removes a safety check: it worked here because adding entries rarely hurts this search; it is not evidence that validation is unnecessary elsewhere, and nothing here is deployed.
- The two adopted changes were not tested together.
- Learning compute differs between arms and was not recorded.
- The hypotheses were written after one throwaway-salt smoke domain (disclosed in the preregistration).
