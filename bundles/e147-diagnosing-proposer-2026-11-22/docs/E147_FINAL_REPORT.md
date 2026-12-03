# E147 Final Report — Self-improvement with a diagnosing proposer

CAIN-42 · FIRME AI CORPORATION · Evolution 147 · **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

Preregistration `docs/evolution/E147_PREREGISTRATION.md` (commit 847e79358). Bundle Merkle root `9f42c6d92eab6bf81e24506b2b5248c3cc8f9e855c69925bbd662bd90e0f8394`.

## Did the system improve itself?

**Not established.** The loop did not produce a gain that clears the preregistered test.

* **H1 (INCONCLUSIVE):** diagnostic branches' final configs vs G0: mean gain 0.003541625 over 8 branches, t 1.0, one-sided p 0.1753 (reverse p 0.8247); branches up/down 1/0.
* **H1b identification:** final 0.784375 vs G0 0.783333 (non-inferior: True).
* **H1d transfer (unfamiliar domain):** mean gain -0.001141 (non-inferior: True).
* **H1c vs E146:** one-sided p 0.252814 that diagnostic gains exceed E146's.
* **Arms (exploratory):** mean gain {"diagnostic": 0.003542, "paramonly": 0.0, "randomgenes": 0.0}; diagnostic > paramonly p 0.666667; diagnostic > randomgenes p 0.666667.
* **Promotions:** {"diagnostic": {"attempts": 64, "promotions": 1}, "paramonly": {"attempts": 32, "promotions": 0}, "randomgenes": {"attempts": 32, "promotions": 0}} (E145: 11/96 harmful; E146: 1/96 false positive).
* Per generation: child − parent -0.003223; child − first proposal 0.039456; 2x compute − parent -0.005066; child − 2x-compute parent 0.001843.

## Final audits

| Branch | Arm | Promotions | Final − G0 (hidden, 120) | Identification final / G0 | Unfamiliar gain | Genes (noise, stopper, repeat) |
|---|---|---|---|---|---|---|
| diagnostic-0 | diagnostic | 0 | 0.0 | 0.775 / 0.775 | 0.0 | fixed, threshold, 0 |
| diagnostic-1 | diagnostic | 0 | 0.0 | 0.725 / 0.725 | 0.0 | fixed, threshold, 0 |
| diagnostic-2 | diagnostic | 1 | 0.028333 | 0.8083333333333333 / 0.7916666666666666 | -0.01825 | fixed, threshold, 0 |
| diagnostic-3 | diagnostic | 0 | 0.0 | 0.7833333333333333 / 0.7833333333333333 | 0.0 | fixed, threshold, 0 |
| diagnostic-4 | diagnostic | 0 | 0.0 | 0.75 / 0.75 | 0.0 | fixed, threshold, 0 |
| diagnostic-5 | diagnostic | 0 | 0.0 | 0.7833333333333333 / 0.7833333333333333 | 0.0 | fixed, threshold, 0 |
| diagnostic-6 | diagnostic | 0 | 0.0 | 0.825 / 0.825 | 0.0 | fixed, threshold, 0 |
| diagnostic-7 | diagnostic | 0 | 0.0 | 0.7666666666666667 / 0.7666666666666667 | 0.0 | fixed, threshold, 0 |
| paramonly-0 | paramonly | 0 | 0.0 | 0.775 / 0.775 | 0.0 | fixed, threshold, 0 |
| paramonly-1 | paramonly | 0 | 0.0 | 0.75 / 0.75 | 0.0 | fixed, threshold, 0 |
| paramonly-2 | paramonly | 0 | 0.0 | 0.775 / 0.775 | 0.0 | fixed, threshold, 0 |
| paramonly-3 | paramonly | 0 | 0.0 | 0.825 / 0.825 | 0.0 | fixed, threshold, 0 |
| randomgenes-0 | randomgenes | 0 | 0.0 | 0.825 / 0.825 | 0.0 | fixed, threshold, 0 |
| randomgenes-1 | randomgenes | 0 | 0.0 | 0.825 / 0.825 | 0.0 | fixed, threshold, 0 |
| randomgenes-2 | randomgenes | 0 | 0.0 | 0.7666666666666667 / 0.7666666666666667 | 0.0 | fixed, threshold, 0 |
| randomgenes-3 | randomgenes | 0 | 0.0 | 0.7916666666666666 / 0.7916666666666666 | 0.0 | fixed, threshold, 0 |

## What this is and is not

The system selected and composed mechanisms from a designed library (learned noise, value-of-information stopping, repeat queries) and tuned their parameters, guided by its own failure diagnosis, at fixed compute per decision. It did not write new code. Whatever H1 says is about this agent in this constructed domain and one unfamiliar domain; it is not open-ended RSI and not AGI. Improving the improver itself is the next, still-locked step.

## Counts

144 valid units ({"audit": 16, "primary": 128}), 0 failed; cumulative 9,937. Wall clock 3143.9 s; worker CPU 2396.9 s; $0; 0 model calls.

## Gates

| Gate | Status | Evidence |
|---|---|---|
| G1 preregistered before any unit | **PASS** | plan commit 847e79358; headroom probe disclosed in the plan |
| G2 all 144 units complete | **PASS** | 144/144 valid, 0 failed, 0 invalid |
| G3 promotions follow the E146 rule (recomputed) | **PASS** | verifier recomputes (a)-(c) for every generation |
| G4 H1 tested | **PASS** | H1 INCONCLUSIVE |
| G5 attribution arms run | **PASS** | {"diagnostic": 0.003542, "paramonly": 0.0, "randomgenes": 0.0} |
| G6 transfer to an unfamiliar domain checked | **PASS** | mean unfamiliar gain -0.001141 |
| G7 offline verifier from a clean copy | **PASS** | 19/19 checks passed |
| G8 three sites + HF show one E147 snapshot | **PASS** | {"https://cainstudio.online": [27, "89beaf663582ead18fa8904ef94d04cdea5bca43189040790184a1513ec4c5a0"], "https://clawx.click": [27, "89beaf663582ead18fa8904ef94 |
| G9 public bundle equals local | **PASS** | MANIFEST.json identical |
| G10 outside check | **BLOCKED** | reviewer kit in the bundle; no outside party has run it |

Tally {"PASS": 9, "BLOCKED": 1}.

## Verify

```
python3 -I artifacts/e147/offline_verifier/verify_e147_offline.py artifacts/e147
```
Public: https://clawx.click/evidence/e147-diagnosing-proposer-2026-11-22/ · https://cainstudio.online/proof/bundle/e147-diagnosing-proposer-2026-11-22/
