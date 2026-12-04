# E150 Failure Analysis

CAIN-42 · FIRME AI CORPORATION · Evolution 150 · **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Gates not passed

| Gate | Status | Evidence |
|---|---|---|
| G7 | PARTIAL | H1 INCONCLUSIVE |
| G8 | PARTIAL | H2 NOT_SUPPORTED |
| G11 | PARTIAL | H3a NOT_SUPPORTED, H3b NOT_SUPPORTED |
| G12 | PARTIAL | H5 NOT_SUPPORTED on vultr |
| G13 | PARTIAL | H8 NOT_SUPPORTED |
| G16 | NOT_APPLICABLE | ablation: NOT_APPLICABLE (C3 = G0: no changed fields, so the preregistered ablation has nothing to test) |
| G17 | PARTIAL | OS isolation (nobody, empty network namespace, hard timeout); MCPGate not in the execution path |
| G21 | PENDING | set by the live cross-site check after publication (E150_PUBLICATION_AUDIT.md) |

## Rejected generations

- C1: CONFIRMATION_REJECTED (dev confirmation gain -0.004754)
- C2: CONFIRMATION_REJECTED (dev confirmation gain -0.013924)
- C3: CONFIRMATION_REJECTED (dev confirmation gain -0.001135)
- D3: CONFIRMATION_REJECTED (dev confirmation gain 0.005573)
- B1: CONFIRMATION_REJECTED (dev confirmation gain -0.006694)
- B2: CONFIRMATION_REJECTED (dev confirmation gain -0.005653)
- R2: CONFIRMATION_REJECTED (dev confirmation gain -0.013924)

## Limits that bound every result

- Constructed task families; the research genome composes human-designed mechanisms and does not write code.
- Mechanisms not implemented: research memory, counterfactual design by the researcher, negative-result learning, meta-calibration, adversarial self-audit.
- Replication on a separate host in the same administrative domain; no external reviewer; external benchmarks blocked.
