# E253 — Final report: nested validation + cross-validated selection

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: NOT_SUPPORTED.** Cross-validated feature-pair selection **beat static max-MI** on 24 fresh sealed worlds (H1 and H3 supported), but it did **not** beat the compute-matched 48-candidate control (H2), so the preregistered verdict is NOT_SUPPORTED. A train-exhaustive selector also beat the CV selector on sealed (H5 NOT_SUPPORTED).

## Sealed objective
| Arm | Sealed |
|---|---|
| G0 | **0.5790** |
| final | **0.6850** |
| compute48 | **0.6850** |
| random | **0.5468** |
| train_selected | **0.6850** |

## Hypotheses
| Hypothesis | Verdict |
|---|---|
| H1_cv_gt_G0 | **SUPPORTED** |
| H2_gt_compute | **NOT_SUPPORTED** |
| H3_gt_random | **SUPPORTED** |
| H5_val_gt_train | **NOT_SUPPORTED** |
| H4_hardening | **SUPPORTED** |
| H6_external_review | **BLOCKED** |

## What is real
- **H1 SUPPORTED:** CV selection **0.6850** vs max-MI **0.5790** on sealed.
- **H3 SUPPORTED:** CV beats random (0.5468).
- **H2 NOT_SUPPORTED:** the compute-matched 48-candidate search reached **0.6850**.
- **H5 NOT_SUPPORTED:** train-exhaustive selected **0.6850** on sealed, above CV.
- **H4 SUPPORTED:** checkpoint chain and resume reconstruction verify.

The first genuine positive in this line is narrow: **cross-validation beats a static MI heuristic**, but a compute-matched search does at least as well, and exhaustive training selection did better on these worlds. It is not an RSI claim.

## Hardening
Checkpoints aligned; resume reconstructs gen2; no model calls; $0 API. The external reviewer is **NOT OBTAINED**, gate BLOCKED.

## Limits
- constructed DNF task; 16 train + 16 val + 24 sealed worlds
- non-LLM DSL; 0 API calls
- external reviewer NOT OBTAINED
- same team; no third-party audit
