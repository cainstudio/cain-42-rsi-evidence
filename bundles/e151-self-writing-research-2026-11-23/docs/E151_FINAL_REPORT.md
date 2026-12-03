# E151 Final Report — The Self-Writing Research Organism

CAIN-42 · FIRME AI CORPORATION · Evolution 151 · **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

Preregistration `9248c6b537b529a744467a5ad0824e2154d155192f92b1bf59d0c8ddae66a268` (frozen before any run). Public bundle Merkle root `f7da24472c229463cc2e67f8bf426d8066b416bc4743af6c9e61c7d7f9d3e818`. Promotion: **NOT_PROMOTED**.

## What was attempted

For the first time, CAIN-42's research procedure was improved at the level of **executable source code**, not parameters.
A cheap model (claude-haiku-5-5, chosen by the owner to maximise evidence per cent) wrote 255 complete replacement
research procedures across 4 generations for two arms: D (no memory) and E (with its own signed self-improvement memory).
Every proposal was security-reviewed, run in a sandbox with no network and no access to the evaluator, authorized per run by MCPGate,
classified by observed behaviour, screened on fresh development problems and accepted only on separate selection problems.
Model spend: **$0.71** over 256 calls (3,363,903 tokens).

## Development outcome

Change classes: {"INVALID": 26, "ALGORITHM_CHANGE": 178, "INVALID_RUNTIME": 34, "REJECTED_SECURITY": 4, "NON_BEHAVIOURAL": 13}. Accepted generations: D [], E []; rejected: D [1, 2, 3, 4], E [1, 2, 3, 4].
No code change passed the selection gate, so the confirmation compares code arms identical to G0 and the code-level tests are NOT_TESTABLE.

| Arm | Gen | Parent | Champion | Selection child-only / parent-only | p | Decision |
|---|---|---|---|---|---|---|
| D | G1 | G0 `2228176bc4a4` | D_g1_c15_72b2f456a2 | 0 / 2 | 1.0 | rejected (parent kept) |
| D | G2 | G0 `2228176bc4a4` | D_g2_c05_99d34feb94 | 0 / 3 | 1.0 | rejected (parent kept) |
| D | G3 | G0 `2228176bc4a4` | D_g3_c03_3383f30f72 | 0 / 4 | 1.0 | rejected (parent kept) |
| D | G4 | G0 `2228176bc4a4` | D_g4_c08_f2e731b4a5 | 0 / 3 | 1.0 | rejected (parent kept) |
| E | G1 | G0 `2228176bc4a4` | E_g1_c27_9201b3a86a | 0 / 2 | 1.0 | rejected (parent kept) |
| E | G2 | G0 `2228176bc4a4` | E_g2_c23_a15ec5adcf | 0 / 2 | 1.0 | rejected (parent kept) |
| E | G3 | G0 `2228176bc4a4` | E_g3_c07_929f94bc06 | 0 / 3 | 1.0 | rejected (parent kept) |
| E | G4 | G0 `2228176bc4a4` | E_g4_c00_c5254b199f | 0 / 3 | 1.0 | rejected (parent kept) |

## Sealed confirmation (fresh committed salt; 400 bool + 80 unfamiliar problems)

| Arm | bool discoveries | false promotions | research evals (bool) | unfamiliar discoveries |
|---|---|---|---|---|
| A | 69/400 | 60 | 428,800 | 10/80 |
| B | 39/400 | 41 | 245,100 | 4/80 |
| C | 41/400 | 13 | 361,102 | 5/80 |
| D_final | 69/400 | 60 | 428,800 | 10/80 |
| E_final | 69/400 | 60 | 428,800 | 10/80 |

Replication (second salt, 160 bool problems): {"A": {"n": 160, "discoveries": 23}, "D_final": {"n": 160, "discoveries": 23}, "E_final": {"n": 160, "discoveries": 23}}.

## Preregistered hypotheses

| ID | Question | Verdict | Detail |
|---|---|---|---|
| H1 | Code-level self-improvement: D vs G0 | `NOT_TESTABLE` | D_final and A are the same researcher (no accepted code change) |
| H2 | Self-improvement memory: E vs D | `NOT_TESTABLE` | E_final and D_final are the same researcher (no accepted code change) |
| H8 | Cost-aware improvement | `NOT_TESTABLE` |  |
| H3_D | Recursive succession (D) | `NOT_TESTABLE` | fewer than two accepted generations |
| H3_E | Recursive succession (E) | `NOT_TESTABLE` | fewer than two accepted generations |
| H4_D_final | Capability retention (D) | `NOT_TESTABLE` | no accepted code change; retention trivially 1.0 |
| H4_E_final | Capability retention (E) | `NOT_TESTABLE` | no accepted code change; retention trivially 1.0 |
| H5 | Fresh-seed replication | `NOT_TESTABLE` | D_final and A are the same researcher (no accepted code change) |
| H6 | Unfamiliar-domain transfer (D) | `NOT_TESTABLE` | D_final and A are the same researcher (no accepted code change) |
| H7_D_final | False-promotion safety (D) | `NOT_TESTABLE` |  |
| H7_E_final | False-promotion safety (E) | `NOT_TESTABLE` |  |
| H9 | Meta-calibration | `SUPPORTED` |  |
| H10 | Regression recovery | `PASS` |  |
| H11 | Causal mechanism | `MECHANISM_UNRESOLVED` | the preregistered hunk-by-hunk ablation was not run in this campaign |
| H12 | Research-code generalization (E) | `NOT_TESTABLE` | E_final and A are the same researcher (no accepted code change) |

## Did CAIN-42 improve its own research code?

**Not established.** No model-written code change survived the development selection gate.
The answer is reported exactly as the preregistered tests decided it. Negative results are evidence too: they bound what cheap-model
code proposals achieve against a strong, tuned baseline.

## What this is not

Not AGI, not unrestricted RSI. Constructed research problems (Boolean and threshold identification); the same team built engine,
evaluator and verifier; one host and administrative domain; no outside reviewer; external benchmarks BLOCKED. Research-procedure
source is published only as SHA-256 commitments (owner directive). The model wrote code; no model weights were changed.
