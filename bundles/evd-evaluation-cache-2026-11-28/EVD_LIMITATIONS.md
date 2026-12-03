# EVD Limitations

- Constructed microcosm: 256 Bernoulli rows in 16 disjoint designs; a campaign is 96 design requests under a 128-label budget.
- The eight agents draw designs from the committed salt, not from a learned policy; the study measures evidence accounting, not agent intelligence.
- Only row-level caching within a campaign is tested; cross-campaign caches, design-level caches and partial-credit reuse are not.
- The promotion rule is a one-sided 99% Wilson bound; other boundaries, alpha levels and sequential designs are not tested.
- The duplication is designed by a shared 16-design pool; an adversary that targets the most favourable designs is not modelled.
- Two salts on one host; the examiner is a program, not an independent human reviewer.
- 0 model calls; external reviewer NOT OBTAINED; no third-party audit; not general RSI.

- The auditor rebuilds the 192-row worlds, the 12 designs, the 128 requests of every campaign and both
  accounting modes from the revealed salts, and verifies every exported memory entry's SHA-256 link and
  Ed25519 signature against seed-derived public keys.
- The cache is per campaign. A cross-campaign cache would change the duplication structure and is not tested.
- The duplication is a 70/30 preference policy; a strategic adversary that targets a high-scoring design
  is a different (and stronger) attack.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
