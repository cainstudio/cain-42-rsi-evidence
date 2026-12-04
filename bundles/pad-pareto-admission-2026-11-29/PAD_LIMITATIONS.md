# PAD limits

- **Record-level only.** Engine source is withheld; the auditor recomputes every decision and every
  hypothesis from the per-generation rows but **cannot re-measure the final TEST structure**. If the
  final TEST score were inflated in the report, the record-level auditor would not detect it.
- **Constructed microcosm.** The world is a hidden-regime partially observable environment; this is not
  an external benchmark and not a customer workload.
- **Deterministic, not model calls.** 0 model calls; every number is a deterministic function of the
  committed salts and the frozen engine.
- **Two salts, one host.** Replication is a second committed salt, not an independent reviewer.
- **One rule family.** PARETO is one dimension-wise rule with a fixed hard cap (0.10). Other aggregation
  rules (Pareto fronts over >2 objectives, per-world thresholds, lexicographic rules) are not tested.
- **No external review.** `NOT OBTAINED`.
