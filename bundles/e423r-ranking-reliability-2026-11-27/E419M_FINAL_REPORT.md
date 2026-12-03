# E423-R — The reliability of a governed memory's ranking

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: PARTIAL**

**Exploratory finding (post-hoc, not preregistered): the whole ranking is reliable; the winner is not.**

## The measurement

| N worlds | whole rho (P) | whole rho (R) | top-1 (P) | top-1 (R) | top-6 order rho (P) | top-6 order rho (R) |
|---|---|---|---|---|---|---|
| 4 | 0.815 | 0.778 | 0.899 | 0.204 | 0.084 | -0.088 |
| 8 | 0.891 | 0.841 | 0.807 | 0.286 | 0.203 | -0.171 |
| 16 | 0.923 | 0.869 | 0.727 | 0.231 | 0.252 | -0.282 |
| 24 | 0.934 | 0.864 | 0.743 | 0.156 | 0.329 | -0.363 |
| 32 | 0.943 | 0.858 | 0.837 | 0.089 | 0.443 | -0.401 |
| 40 | 0.950 | 0.862 | 1.000 | 0.000 | 0.500 | -0.500 |

## Preregistered hypotheses

- **H10_integrity**: SUPPORTED
- **H11_external_review**: BLOCKED
- **H1_eight_is_unreliable**: NOT_SUPPORTED
- **H2_thirty_two_still_short**: NOT_SUPPORTED
- **H3_reliability_monotone**: SUPPORTED
- **H4_spearman_brown**: SUPPORTED
- **H5_more_than_forty**: NOT_SUPPORTED
- **H6_pooling_gain**: NOT_SUPPORTED
- **H7_plateau_set_is_findable**: SUPPORTED
- **H8_fabrication_frontier**: SUPPORTED
- **H9_replication**: NOT_SUPPORTED

## What this shows

The twelve-procedure ranking reproduces from eight independent worlds (whole-ranking rho 0.89 primary, 0.84 replication). That reliability is carried by the gap between the plateau and the clearly weak procedures: the top-six **membership** is 6/6 on both salts. Inside the plateau the order does not reproduce: the top-six order correlation falls to 0.50 (primary) and -0.50 (replication), and top-1 agreement is 1.00 / 0.00 at 40 worlds. A campaign that promotes the single best procedure is therefore promoting a sample artefact, not an improvement.

**Constructive rule:** a rank correlation is not a winner test. Either promote a portfolio of the tied leaders, or add a qualitatively new gene that creates a gap larger than the sampling floor, or require a pre-specified minimum detectable difference before calling a change an improvement. The spot-check frontier is separate and positive: 4 checked rows catch a 20-row fabrication (p=0.947); a one-row edit needs 36 of 40 (p=0.90).

## Limits

- Constructed DNF worlds; deterministic agents, not LLM agents; 0 model calls.
- One host, one SQLite file; memory is evidence, never authority.
- A world outcome is one boolean; panels are fixed and balanced across pools.
- Reliability is estimated by repeated split-half and out-of-sample rank correlation; it is not a proof.
- The 12-procedure candidate set is stratified after a pilot on separate salts; the pilot is disclosed.
- External reviewer NOT OBTAINED; no third-party audit; not general RSI.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
