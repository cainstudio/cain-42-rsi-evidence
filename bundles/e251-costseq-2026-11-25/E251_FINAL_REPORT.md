# E251 — Final report: cost-aware sequential synthesis with checkpoint/resume

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: NOT_SUPPORTED.** A checkpointed cost-aware sequential DSL synthesizer was tested on DNF rule learning with feature costs. **The checkpoint/resume hardening passed (H4)** after two real defects were found and fixed. The final program did **not** beat G0.

## Sealed objective (higher is better)
| Arm | Sealed |
|---|---|
| G0 | **0.6069** |
| final | **0.5183** |
| compute48 | **0.5183** |
| random | **0.5183** |

## Hypotheses
| Hypothesis | Verdict |
|---|---|
| H1_synth_gt_G0 | **NOT_SUPPORTED** |
| H2_gt_compute | **NOT_SUPPORTED** |
| H3_gt_random | **NOT_SUPPORTED** |
| H4_checkpoint_resume | **SUPPORTED** |
| H5_external_review | **BLOCKED** |

The final program selected on 12 dev worlds was `{'kind': 'random'}`, which scored well on dev but failed on the 16 sealed worlds. G0 max-MI remained stronger. This is the overfitting lesson in its clearest form: **development-only promotion can select a noisy policy**.

## Hardening: two real bugs caught
- **D1:** the `random` policy used Python `hash()`, process-randomized, so resume could not reconstruct it.
- **D2:** the checkpoint stored candidates unsorted while scores were sorted, so resume aligned the wrong program to a score.
Both were fixed; the published v3 checkpoint chain and resume reconstruction both verify (H4 SUPPORTED). The earlier runs are preserved as negative evidence.

## Resources
6 settled calls, $0.034080, wall 21.94 s.

## Limits
- constructed DNF task; 12 dev + 16 sealed worlds
- one model, two trace calls; DSL human-designed
- external reviewer NOT OBTAINED
- same team; no third-party audit
