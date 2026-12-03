# RDX-2 — the research director on a hard family

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL.

Preregistered hard-family endpoint (H3, 4 literals), two fresh salt pairs, equal 900-evaluation
meta budgets. A frozen low-cap procedure is compared with random, human-designed, flat meta-selection,
ambiguity-directed meta-selection, and a six-generation procedure chain.

**Verdict:** `PARTIAL`.

## Primary endpoint (H3, held-out salt)

| arm | H3 solve |
|---|---|
| ACTIVE | 0.7708 |
| CHAIN0 | 0.7708 |
| CHAIN1 | 0.7708 |
| CHAIN2 | 0.7708 |
| CHAIN3 | 0.7708 |
| CHAIN4 | 0.7708 |
| CHAIN5 | 0.7708 |
| CHAIN6 | 0.7708 |
| FLAT | 0.7708 |
| HUMAN | 0.7708 |
| RANDOM | 0.7708 |
| FROZEN | 0.5833 |

## The honest attribution

FLAT, RANDOM, HUMAN and ACTIVE all score **0.7708**; the frozen procedure scores **0.5833**.
The gain is therefore **not meta-selection**: a random pick among the 12 procedures does just as well,
because most of the grid has a cap of 96 or 128 and the frozen baseline is pinned at 96. The research
director adds **0.0000** over flat selection, and the six-generation chain adds **0.0000** — it
converges at generation 0. Level E is **not** supported.

The salt split matters: the pooled H1 gain is +0.1875 (p=0.00195), but salt 2 alone is +0.0417,
below the preregistered +0.10 gate, so H7 fails and the verdict is PARTIAL.

## Hypotheses

- **H1_meta_selection_works** — SUPPORTED: FLAT - FROZEN >= +0.10 on the hard family H3 (pooled, CI>0) → {'ci95': [0.0759, 0.2991], 'mde': 0.1595, 'mean': 0.1875, 'n': 48, 'nonties': 9, 'p': 0.001953, 'wins': 9}
- **H2_level_e** — NOT SUPPORTED: CHAIN6 - FLAT >= +0.05 on H3 (equal 900 meta evals) → {'ci95': [0.0, 0.0], 'mde': 0.0, 'mean': 0.0, 'n': 48, 'nonties': 0, 'p': 1.0, 'wins': 0}
- **H3_compounding** — NOT SUPPORTED: CHAIN6 - CHAIN0 >= +0.05 on H3 → {'ci95': [0.0, 0.0], 'mde': 0.0, 'mean': 0.0, 'n': 48, 'nonties': 0, 'p': 1.0, 'wins': 0}
- **H4_director** — NOT SUPPORTED: ACTIVE - FLAT >= +0.05 on H3 → {'ci95': [0.0, 0.0], 'mde': 0.0, 'mean': 0.0, 'n': 48, 'nonties': 0, 'p': 1.0, 'wins': 0}
- **H5_far_transfer** — SUPPORTED: FAR: FLAT - FROZEN >= +0.05 and CHAIN6 >= FLAT - 0.05 → {'chain_minus_flat': {'ci95': [0.0, 0.0], 'mde': 0.0, 'mean': 0.0, 'n': 96, 'nonties': 0, 'p': 1.0, 'wins': 0}, 'flat_minus_frozen': {'ci95': [0.0427, 0.1656], 'mde': 0.0878, 'mean': 0.1042, 'n': 96, 'nonties': 10, 'p': 0.000977, 'wins': 10}}
- **H6_equal_meta_compute** — SUPPORTED: FLAT, ACTIVE and CHAIN each use 900 meta world-evaluations → [{'active': 900, 'chain': 900, 'flat': 900}, {'active': 900, 'chain': 900, 'flat': 900}]
- **H7_both_salts** — NOT SUPPORTED: H1 and H2 directions hold on each salt → [{'H1': 0.3333, 'H2': 0.0}, {'H1': 0.0417, 'H2': 0.0}]
- **H8_restart** — SUPPORTED: the final procedure reproduces its target rows exactly on a fresh replay → checked by the offline verifier

## What this rules out

It rules out 'the meta-search is the capability' on this family. The next experiment must make the
candidate set cost-sensitive (so a random pick is not already near-optimal) and add a FLAT-vs-RANDOM
gate; this study omitted that gate and that omission is published.

**Limit:** constructed pair-XOR microcosm; H3 is in the seen set; the six generations are a procedure
chain, not six meta-levels; one host; no external reviewer.
