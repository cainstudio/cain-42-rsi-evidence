# KSR-34 forensic baseline (written 2026-12-03, before sealing KSR-34)

States are kept separate: prompt / implementation / executed / sealed / externally reproduced.
No KSR study has an external reproduction (count 0).

| Study | State | Seal | Note |
|---|---|---|---|
| KSR-25 | sealed | OMEGA-000001653 ALLOWED | latent-subgoal bridge mining; decision-grade at 128 worlds |
| KSR-25X | sealed | OMEGA-000001655 ALLOWED | bridge-disjoint audit |
| KSR-25L | sealed | OMEGA-000001657 ALLOWED | long-horizon memory RSI |
| KSR-25M | sealed | OMEGA-000001658 ALLOWED | retention-policy RSI |
| KSR-26 | seal DENIED | OMEGA-000001656 DENIED | model-invented miners; bundle refused by the sealer (not an approval) |
| KSR-27 | executed, unsealed | none in index | model-authored budget curve; verdict BUDGET_CURVE_REPLICATED_PRIOR_NULL; page /ksr27.html |
| KSR-28 | published by a concurrent session | not in local index | capacity allocation; page /ksr28.html |
| KSR-28P | sealed | OMEGA-000001661 ALLOWED | persistent governed memory RSI; PARTIAL (H5 below SESOI) |
| KSR-29I | executed, unsealed | none in index | placement-aware insider; PLACEMENT_AWARE_INSIDER_DEFEATED_PARTIAL |
| KSR-30 | executed, unsealed | none in index | best-of-N / revision results file only |
| KSR-31 | executed, unsealed | none in index | rows + live-meta log; no bundle |
| KSR-32 | frozen, NOT RUN | none | prereg/freeze 13:27Z; recursive_compounding.py changed after the freeze; no confirmatory rows |
| KSR-33 | frozen, NOT RUN (confirmatory) | none | freeze v2 13:42Z commits salts in keys/, but campaign.py generates fresh salts and evaluates a hypothesis set that does not match the preregistered 40; only a smoke run exists (archived) |

## Strongest verified substrate used by KSR-34
KSR-24 synthesizer + KSR-25 subgoal miner + KSR-28P governed memory (all sealed ALLOWED).

## Unresolved bottleneck carried into KSR-34
A self-adapting improver has not been shown to beat a well-chosen fixed operator at equal budget; prior KSR compounding was within-lineage accumulation.

## Disclosure
KSR-32 and KSR-33 were not run as confirmatory studies in this cycle; their freezes are preserved unchanged and their results are NOT_RUN. KSR-34's own analysis correction D1 is in KSR34_ANALYSIS_CORRECTION.json.
