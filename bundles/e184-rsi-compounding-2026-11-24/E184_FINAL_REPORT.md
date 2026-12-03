# E184 — Confirmatory test: does the RSI capability stack compound per step?

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict: COMPOUNDING_SUPPORTED.**

Preregistration frozen at **2026-11-24T16:06:03Z**, before any sealed task was generated. Three independent
replications, **48 fresh sealed tasks each (144 total)**, salts committed by hash before the run and revealed
after it. Per-step exact McNemar is the primary test.

## Per-replication steps (child-only/parent-only, one-sided p)
| Rep | G1 vs G0 | G2 vs G1 | G3 vs G2 | G4 vs G3 |
|---|---|---|---|---|
| rep1 | 12/0 p=0.0002 | 13/0 p=0.0001 | 3/0 p=0.1250 | 2/0 p=0.2500 |
| rep2 | 20/0 p=0.0000 | 7/0 p=0.0078 | 3/0 p=0.1250 | 0/0 p=1.0000 |
| rep3 | 6/0 p=0.0156 | 3/0 p=0.1250 | 1/0 p=0.5000 | 0/0 p=1.0000 |

## Pooled across the three replications
| Step | Child-only | Parent-only | p one-sided | Holm |
|---|---|---|---|---|
| G1 vs G0 | 38 | 0 | 0.000000 | 7.275957614183426e-12 |
| G2 vs G1 | 23 | 0 | 0.000000 | 1.1920928955078125e-07 |
| G3 vs G2 | 7 | 0 | 0.007812 |  |
| G4 vs G3 | 2 | 0 | 0.250000 |  |

**H1 (both per-step effects positive and Holm-adjusted p < 0.05): SUPPORTED.**
The cumulative G2-vs-G0 comparison is descriptive, not the primary test.

## Per-replication curves and controls
| Rep | Sealed curve G0→G4 | 2× control | Retention | Capabilities |
|---|---|---|---|---|
| rep1 | 0.3333 → 0.5833 → 0.8542 → 0.9167 → 0.9583 | flat 0.333333 | True | 11/12 |
| rep2 | 0.3750 → 0.7917 → 0.9375 → 1.0000 → 1.0000 | flat 0.375 | True | 12/12 |
| rep3 | 0.3958 → 0.5208 → 0.5833 → 0.6042 → 0.6042 | flat 0.395833 | True | 11/12 |

## The diagnosis finding
C01 precision/recall per replication: rep1 precision 0.82, recall 0.75 (predict macro-help on G0 failures), rep2 precision 1.00, recall 0.79 (predict macro-help on G0 failures), rep3 precision 0.37, recall 0.44 (predict macro-help on G0 failures)
This is the same blind spot E179 reported: generation 1 missed the largest available improvement because
diagnosis-guided search only flags changes that match the observed failure. Here the stack proposes useful
macros but cannot predict which failures a macro will fix.

## What the confirmatory run says
- H1 per-step compounding: **SUPPORTED**.
- H2 2× control: **SUPPORTED**.
- H3 retention: **SUPPORTED**.
- H4 diagnosis >= 0.50: **NOT_SUPPORTED**.
- H5 capabilities: rep1 11/12, rep2 12/12, rep3 11/12.
- H6 independent verification: **PARTIAL_IP_WITHHELD** — public record verifier; engine source withheld; private full verifier 39/39 before withholding.
- H7 no AGI/general-RSI claim: **PASS**.
- H8 later-step plateau: descriptive; see the table.

## Public verification and the IP limit
The public bundle contains **no engine source**: the CAIN-42 IP rule keeps it private. The frozen preregistration
commits to the engine's SHA-256 (`dc0a9e51…`, `394af59e…`). The public verifier checks the signed record, the
committed-and-revealed salts, every 48-task manifest, every per-step McNemar and the pooled Holm decision, but it
does **not** re-execute the solver. The private full verifier re-executed the engine and passed 39/39 before the
source was withheld. This is a disclosed deviation from H6; an auditor with the private vault can reproduce the run.

## Limits
Constructed four-concept compositional domain; finite macro library; same team wrote domain, solver, tasks and
verifier; no external reviewer; no model calls; one host. This is a confirmatory result **inside** that
constructed domain, not a general RSI claim.
