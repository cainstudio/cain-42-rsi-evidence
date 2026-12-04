# SIB — the provenance vote: identity is not independence

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: `PROVENANCE_VOTE_SUPPORTED`.** Many agents share one governed memory and promote the
research procedure they believe is best. One operator registers many keys and publishes **one genuine
run** of the decoy — the best of 2,048 trials — under all of them. Every duplicate is **true**.

| adversarial condition | KEY | VERIFIED | ROOT (4 roots) | ROOT (10 roots) | ROOT (12 Sybil roots) |
|---|---|---|---|---|---|
| salt 1: decoy promoted | 92% | 92% | 0.0% | 0% | 82% |
| salt 2: decoy promoted | 92% | 92% | 0.0% | 0% | 80% |

- **Re-execution does not help.** VERIFIED re-runs every claim; the duplicated run really happened, so
  every duplicate passes. Its decoy rate equals KEY's exactly (r = 1.00) at 98.5%
  of the decoy's evidence weight.
- **One vote per provenance root works.** At 4 roots the Sybil holds 20% of the
  root weight and the decoy rate falls to 0.0% /
  0.0%; at 10 roots it is 0% /
  0%.
- **Keys scale, roots do not.** Flipping KEY needs a median of 8.0 / 8.0 duplicate
  keys; flipping ROOT needs 8.0 / 8.0 independent **roots**.
- **Fabrication is caught, duplication is not.** A forged 38/40 result is rejected by re-execution
  (0% / 0%) and captured by
  KEY (100% / 100%). The genuine duplicated run is
  the harder attack.
- **The limit is a root majority.** With 12 Sybil **roots** the same rule is captured
  (82% / 80%): provenance converts key
  multiplicity into one vote, not a majority of principals.
- **Capability cost:** promoting the decoy builds the next generation on a 0.45 procedure instead of
  the 0.62 truth — **27.4% worse per trial**.
- **Honest control:** on clean evidence every policy picks the true best in
  100% of rounds (100% salt 2), so the
  root vote costs nothing when there is no adversary.

**0 model calls**, $0 API, two committed salts, eight conditions, five policies, 40 worlds each.

## The law

**Identity is not independence.** A signature proves a key; it does not prove a principal. One genuine
experiment reported under many keys is many true claims and **one** unit of evidence. Re-execution
proves the run happened; only provenance proves it happened once. The rule that follows is one vote
per **independent provenance root**, and the security parameter is the number of honest roots: with
H honest roots one Sybil root can hold at most 1/(H+1) of the root weight, so the decoy's worst case
is `(H*p_decoy + 1)/(H+1)` — 0.56 at H=4 (a 2.5% finite-sample residual) and 0.50 at H=10 (4.9σ below
the truth).

## Limits

Constructed selection microcosm; deterministic binomial draws from the committed salt; the Sybil's
run is genuine but selectively reported; provenance roots are declared and pinned out of band;
40 worlds on one host; **not general RSI**; external reviewer **NOT OBTAINED**.
