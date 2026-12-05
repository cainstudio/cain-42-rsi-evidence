# KSR-70 — Failure-directed recovery and the actual 112/200 state

**Status: AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**

## Verdict

**112/200 earned.** KSR-68 contributes 100 inherited rungs; KSR-69 contributed 5 new earned rungs from 20 harder-condition attempts
(11 failed/partial, 4 correctly declined). KSR-70's fresh-seed recovery re-attempted the 15 unresolved slots:
**7 recovered earned** (101, 103, 105, 109, 111, 112, 118), **4 partial** (102, 104, 117, 119),
**4 declines upheld** (113-116), **0 still failed**. 80 slots remain unrun.

This is not 200/200. The target is 200; the evidence is authoritative.

## KSR-69 harder-condition controls (n=180)

| Contrast | Mean | 95% CI | MDE80 | Status |
|---|---:|---|---:|---|
| CHAIN vs FIRST_ORDER | +0.1972 | [+0.1713, +0.2232] | 0.0370 | CONFIRMED |
| CHAIN vs RANDOM_FEATURE | +0.1162 | [+0.0793, +0.1530] | 0.0526 | CONFIRMED |
| CHAIN vs COMPUTE_MATCHED | +0.1987 | [+0.1729, +0.2244] | 0.0368 | CONFIRMED |

KSR-68's source-level CHAIN vs NO_FILTER is +0.000142 (p=0.647, informative null);
CHAIN vs NO_FILTER_TRANSFER is +0.0302. They are distinct comparisons.

## Recovery details

| Slot | Condition | Original | KSR-70 outcome | Gain | CI | MDE | Retention |
|---|---|---|---:|---|---:|---|---:|
| 101 | cubic | FAIL | RECOVERED_EARNED | +0.6678 | [+0.6438, +0.6918] | 0.0343 | +0.0063 |
| 102 | cubic_dense | FAIL | PARTIAL | +0.2384 | [+0.2056, +0.2711] | 0.0467 | -0.0711 |
| 103 | cubic | FAIL | RECOVERED_EARNED | +0.5368 | [+0.5160, +0.5576] | 0.0297 | +0.0161 |
| 104 | cubic_dense | FAIL | PARTIAL | +0.2443 | [+0.2041, +0.2846] | 0.0575 | +0.0573 |
| 105 | cubic | FAIL | RECOVERED_EARNED | +0.6552 | [+0.6284, +0.6819] | 0.0382 | +0.0404 |
| 109 | quad | FAIL | RECOVERED_EARNED | +0.5211 | [+0.4952, +0.5469] | 0.0369 | +0.0220 |
| 111 | quad_mixed | FAIL | RECOVERED_EARNED | +0.1913 | [+0.1641, +0.2184] | 0.0388 | +0.0010 |
| 112 | quad | FAIL | RECOVERED_EARNED | +0.6159 | [+0.5888, +0.6430] | 0.0387 | +0.0572 |
| 113 | asym | DECLINED_CORRECT | DECLINE_UPHELD | +0.0336 | [+0.0221, +0.0451] | 0.0164 | -0.0033 |
| 114 | dense | DECLINED_CORRECT | DECLINE_UPHELD | +0.0000 | [+0.0000, +0.0000] | 0.0000 | +0.0000 |
| 115 | asym | DECLINED_CORRECT | DECLINE_UPHELD | +0.0274 | [+0.0163, +0.0385] | 0.0159 | -0.0231 |
| 116 | dense | DECLINED_CORRECT | DECLINE_UPHELD | +0.0631 | [+0.0513, +0.0749] | 0.0169 | -0.1128 |
| 117 | cubic_asym | FAIL | PARTIAL | +0.3565 | [+0.3125, +0.4006] | 0.0629 | +0.0256 |
| 118 | quad_cubic | FAIL | RECOVERED_EARNED | +0.5614 | [+0.5322, +0.5906] | 0.0417 | +0.0218 |
| 119 | cubic_asym | FAIL | PARTIAL | +0.3277 | [+0.2888, +0.3666] | 0.0556 | -0.0369 |

## Second-order

KSR-69 shows positive second-order controls on accepted harder-condition rungs. KSR-70's stronger procedure
(depth-5 / full-mixed representation / all actions) recovers 7/15 slots with a mean recovered gain of
0.5356. It is **not** a general second-order breakthrough: 4 slots remain
underpowered or retention-unsafe, and 4 declines are correctly upheld.

## Cost

- KSR-68: gross 55.061757, cost 0.772, net 54.289757 (KSR-68 units).
- KSR-69: gross 8.915956, cost 0.276, net 8.639956 (KSR-69 units).
- KSR-70 recovery: gross 3.749371, cost 13452 candidate-mission units,
  0.278722 per 1k.
- Units are not mixed; no dollar conversion.

## External reproduction

**0.** The package is self-verified; `external_reproduction/` is an open protocol, not a claim.

## Honest limits

- The 15-slot recovery is exploratory (run before the KSR-70 preregistration freeze); it uses the KSR-69 A1-A6 gates.
- 112/200, not 200/200. 80 slots are unrun.
- The nonstationary and conjunction results are specific, not general intelligence claims.
- No AGI, established RSI, or Level E claim.

## Integrity

- Prereg SHA-256: `835b2a273bafc4433f92014ab4a803108283060fcc507c1614b7f52508817a10`
- KSR-68 canonical Merkle: `d69becea94e580f9e02c434d4a6abb5779221d4f2d66493c1c1cb04c70383bb6`
- Verify: `python3 artifacts/ksr70/verify_offline.py`
