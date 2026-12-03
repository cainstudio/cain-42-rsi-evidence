# E246 — Final report: three-generation research-policy evolution against the strongest predecessor

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: NOT_SUPPORTED.** Three generations of executable experiment-selection policy were evolved on confounded causal worlds and sealed on fresh worlds. The final generation **0.3292** beat random (0.4054) but did **not** beat the frozen strongest predecessor (0.3294), the compute-matched 192-candidate search (0.3313) or the independent search (0.3304).

## Sealed MAE (16 fresh-salt worlds; lower is better)

| Arm | Sealed MAE |
|---|---|
| G0 | **0.3294** |
| G1 | **0.3442** |
| G2 | **0.3267** |
| G3 | **0.3292** |
| compute192 | **0.3313** |
| independent192 | **0.3304** |
| greedy | **0.3537** |
| random | **0.4054** |
| marginal | **0.3722** |

## Hypotheses

| Hypothesis | Verdict | Mean Δ | 95% CI | p |
|---|---|---|---|---|
| H1_gt_predecessor | **NOT_SUPPORTED** | -0.0002 | -0.0471 .. 0.0421 | 0.4963 |
| H2_gt_compute_matched | **NOT_SUPPORTED** | -0.0021 | -0.0059 .. 0.0006 | 0.0980 |
| H3_gt_greedy | **NOT_SUPPORTED** | -0.0245 | -0.0898 .. 0.0390 | 0.2349 |
| H4_gt_random | **SUPPORTED** | -0.0762 | -0.1287 .. -0.0336 | 0.0005 |
| H5_gt_marginal | **NOT_SUPPORTED** | -0.0430 | -0.1171 .. 0.0232 | 0.1029 |

## What this means

The evolutionary search found policies that beat random and marginal correlation, but it **did not beat the strongest available researcher** or a compute-matched random search. The three generations did not compound: development G1 0.2300, G2 0.2221, G3 0.2159; sealed G3 is essentially equal to G0. This is the same wall E243 reported (recursive improvement over a weak G0, not over E240/greedy). It is an honest plateau, not an RSI claim.

## Design

16 development worlds, 16 fresh-salt sealed worlds; 7 observed nodes and 2 hidden confounders; 3 interventions per world; MAE of absolute total effects. G1 = best of 64 random weight vectors on development; G2 = best of 64 mutations of G1; G3 = best of 64 mutations of G2. Controls: frozen predecessor, 192-candidate compute-matched search, independent 192-candidate search, greedy, random, marginal. Promotion used development only.

## Limits
- constructed linear SCM; 7 nodes; 16 sealed worlds
- selection policy only, no model calls
- the predecessor is a port of the E243 causal policy family, not a bit-identical E243 model
- same team wrote environment, policies and verifier; no external reviewer
- negative results are published unchanged

## Resources
Wall **358.57 s**, 0 model calls, $0 API, one host.
