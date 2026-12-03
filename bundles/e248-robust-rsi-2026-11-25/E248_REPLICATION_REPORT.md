# E248 — Fresh-Salt Replication & Parallel Throughput Report (Gates G11, G15)

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

- **Throughput:** `18` parallel jobs across `9` distinct OS workers (`max_workers=6`), `52.127s` parallel wall time (`161.922s` cumulative worker-seconds, **`3.11×` speedup**; `73.43s` total wall time).
- **Per-Salt RSI (`e248_ca_dgm_recursive_ast` vs Strongest Frozen):**
  - `salt_main`: `56/66` vs E243 `49/66`, E245 `53/66`
  - `salt_rep1`: `35/66` vs E243 `28/66`, E245 `35/66`
  - `salt_rep2`: `49/66` vs E243 `40/66`, E245 `39/66`
- **Per-Salt Causal BMA vs Frozen Stale MAE:**
  - `salt_main`: BMA `1.6411` vs Frozen `1.9132`, E245 Naive `2.4237`
  - `salt_rep1`: BMA `1.5927` vs Frozen `1.897`, E245 Naive `2.6752`
  - `salt_rep2`: BMA `1.4797` vs Frozen `2.1223`, E245 Naive `2.5961`
