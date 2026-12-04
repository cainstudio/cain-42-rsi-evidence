# PRM — the provenance market: what a root costs

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: `PROVENANCE_MARKET_SUPPORTED`.** SIB showed that one vote per provenance root stops a
single operator's many keys — until the adversary buys a majority of roots. PRM prices that: ten
honest roots each publish **K** distinct verified experiments; the operator buys roots, and each
bought root reports one genuine lucky run under four identities.

| honest work | ROOT s1 | WORK s1 | UNVERIFIED s1 | ROOT s2 | WORK s2 | UNVERIFIED s2 |
|---|---|---|---|---|---|---|
| K1 | 24 | 24 | 6 | 26 | 26 | 7 |
| K2 | 25 | 50 | 12 | 26 | 51 | 13 |
| K4 | 26 | 100 | 26 | 25 | 100 | 25 |

*Bought roots needed to capture (median over 40 worlds).*

- **Verified work is the only honest lever on the price.** At one unit of work, capture costs
  **24 / 26** bought roots under either policy. Doubling honest work raises the
  price to **50 / 51** and redoubling to **100 / 100**.
  **One vote per root ignores the work**: its price stays **26 / 25** even at four units.
- **Unverified work collapses to one vote per root — or worse.** Counting reported claims instead of
  distinct experiments costs only **6 / 7** roots at one unit of work, because the bought root's one run
  reported four times counts four times.
- **The bond price halves with each doubling of work:** **7.08 → 3.40 → 1.70** per root (salt 1) for a
  1,000-trial mission. Verified work makes capture cost *more*, not the same.
- **At the full 160-root pool**, key-level capture is **92%** under verified work at K=4 versus
  **100%** under one vote per root: honest work can price capture out of the market.
- **Honest control:** every policy selects the true best in every world at every work level.

**0 model calls**, $0 API, two committed salts, 3 work levels, 4 policies, 40 worlds each, 160 roots.

## The law

**A root is worth what it costs to buy and what it loses when it is wrong.** One vote per root fixes
the price of a *root*; verified independent work fixes the price of a *voice*. If reported copies are
counted as work, the market collapses to one vote per root and a bought root is four times cheaper.
If honest work is verified, each doubling of work doubles the bond an attacker must post, so a mission
can be priced out of reach — until the attacker buys a majority of roots outright.

## Limits

Constructed selection microcosm; deterministic draws; the bought root's run is genuine but selectively
reported; roots and experiment ids are declared and pinned out of band; 40 worlds on one host; **not
general RSI**; external reviewer **NOT OBTAINED**.
