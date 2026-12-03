# E164 Research Constitution (protected)

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

Frozen before sealed evaluation; its SHA-256 is recorded in `E164_PREREGISTRATION_FREEZE.json`.

## 1. What is protected

- the four interface implementations and their task generators (`interfaces.py`)
- the frozen EGFI integration rule (`strategies.egfi`)
- the preregistered hypotheses, MDE (0.02), Holm family and decision rules
- the sealed task salts, answer keys and the selection cost model
- the verifier, the signing key and the governance boundary
- the independent recomputation

The organism may change strategies, branches and candidate selection. It may not change the
evaluator, the answer keys, the rule after seeing sealed results, the statistics, or the promotion
authority.

## 2. Four genuinely different interfaces

| Interface | Action | Observation | Output |
|---|---|---|---|
| SCALAR | choose a config | noisy scalar | best config |
| REPAIR | apply a program edit | vector of test pass/fail | repaired program |
| CAUSAL | choose an intervention | dataset summary | DAG |
| HYPOTHESIS | query a knowledge graph | directed evidence records | composed relation |

They share one strategy genome on purpose: the transfer test asks whether a strategy learned on one
interface works on another. They are **constructed by the same team**; none is an external benchmark.

## 3. Preregistered integration test

EGFI: start from the better branch on the common validation split; for every field in declaration
order, try the other branch's value and keep it only if validation strictly improves. Baseline: the
better branch (best individual). Compute control: best individual plus the same number of random
validation evaluations (`random_plus`).

The E163 exploratory result (+0.0453, Holm p 0.0030) is the thing being replicated. A null or
negative result is published unchanged and is the expected scientific outcome if the original was a
selection artifact.

## 4. Validation-signal audit and adoption rule

Three signals are compared against sealed performance: in-sample dev, within-family validation, and
cross-family validation (other interfaces). Cross-family validation is adopted as the default only
if the bootstrap CI of (rho_cross − rho_within) excludes 0, the mean difference is at least 0.20, and
rho_cross is positive. Otherwise it is not adopted, and the report says so.

## 5. Meta-cost rule

Selection cost C = (pool size × validation tasks) / sealed tasks = 12 campaigns. Break-even
N = C·w0/(w1 − w0) if the integration wins more sealed tasks. Deploy only if the H1 gain is
significant **and** N ≤ 50. A break-even beyond the horizon is a stop signal, not a success.

## 6. Anti-gaming

- sealed salt committed by SHA-256 before evaluation and revealed afterwards
- no optional stopping; one preregistered pass
- per-interface and per-seed results are never averaged away
- arms that return the baseline genome are reported as inactive, not as a gain
- a strategy that wins validation but loses sealed is a transfer failure, not a success

## 7. Status language

AGI: NOT ESTABLISHED. RSI: EXPERIMENTAL. No human-level intelligence, unrestricted RSI,
consciousness or certification is claimed. The evidence key is self-generated (integrity, not
identity). The governance boundary is loopback on one host, not production MCPGate. PBFT is not used
(the cluster is quarantined after the mr-03 incident).
