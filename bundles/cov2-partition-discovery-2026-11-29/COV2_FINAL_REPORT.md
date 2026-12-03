# COV-2 — the partition was easier to find than to lose

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL** · **Verdict: `NOT_SUPPORTED`** · external review NOT OBTAINED · 0 model calls

| salt | PASSIVE80 (score / partition) | PASSIVE200 | INTERVENTIONAL |
|---|---|---|---|
<tr><td>ae442faa</td><td>1.0000 / 1.00</td><td>1.0000 / 1.00</td><td>1.0000 / 1.00</td></tr><tr><td>e34f3ef9</td><td>1.0000 / 1.00</td><td>1.0000 / 1.00</td><td>1.0000 / 1.00</td></tr>

## Hypotheses
- **D1_interventional_reaches_ceiling**: True
- **D2_interventions_beat_passive**: False
- **D3_partition_recovered**: True
- **D4_budget_reported**: False
- **D5_deterministic**: True
- **D6_external_review**: BLOCKED

## What the experiment found
1. **The partition is passively identifiable.** All three policies score 1.0000 /
   1.0000 and recover the true partition in every environment. My hypothesis that an
   interventional query policy is required to find it is **false at this size**.
2. **Interventions therefore add nothing (D2 FAIL):** they cost 140 rows for the same accuracy, so the rational
   policy is passive sampling. This closes the "declare vs discover" gap COV-1 left open in the easy direction.
3. **D4 FAIL is my error, not the system's:** the preregistered row count (320) does not match the implemented
   policy (140). It is published as a failure with the exported counts.
4. Determinism and partition recovery hold on both salts.

## Where this leaves the line
Coverage is the ceiling (COV-1); the partition is discoverable passively (COV-2). The remaining gap is the
**tree class itself**: discovering which functions the group trees may take, not which features they use.
That is the next experiment.

## Limits
Designed generator; 10 enumerated partitions; known-truth partition scoring; two salts on one host; engine
withheld; no external reviewer.