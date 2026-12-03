# E316 — Limitations

- Constructed exact-length DNF worlds; two grammars; the E306 identification and certificate
  engines are pinned by SHA-256.
- Certificates differ by **query order**, not guaranteed row-disjointness; overlap is not
  measured here.
- The attacker models are **designed**: even spread for denial, greedy whole-certificate
  purchase for forgery. They are not optimal adversaries for every correlated certificate set.
- The verifier audits exactly **one** certificate uniformly; mixed or partial policies are not
  tested.
- Budgets are **oracle lie rows**, not money, latency or a general cost model.
- The defender's cost is k-times the certificate rows; labels and identification time are not
  priced.
- **H4 was corrected after the run.** The first aggregation used a single global budget instead
  of each set's own min m; the corrected per-set statistic is published with the raw rows and
  the as-shipped value. The correction is not a re-run.
- 48 runs, up to 4 certificates each, 200 draws per cell; one host; 0 model calls; $0 API.
- External reviewer **NOT OBTAINED**; same team wrote worlds, certificates, attacker model and
  verifier; no third-party audit; self-generated evidence key (integrity, not identity).
- **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL.**
