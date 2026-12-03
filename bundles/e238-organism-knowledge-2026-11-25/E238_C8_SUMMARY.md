# E238 c8 — Does knowledge the organism learned itself make a frontier model better?

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

Preregistration: E238 PART1 `cb401c1d3` (frozen before any sealed call). Model `claude-haiku-5-5`, Message Batches, effort medium, max_tokens 4000, structured output. A task counts as solved only if the program is exact on the 5 shown examples and on 200 hidden probes. Standalone verifier `c8_verify.py` re-executes every answer: **19/19**.

## Main salt (432 sealed tasks, 9 families incl. new G/H/I; $0.87)
| | solved |
|---|---|
| model alone | 208 |
| model + CAIN-learned library | 228 |
| model + random library (count/length matched) | 200 |
| organism alone (its own search, $0) | 254 |

- H-M1 library > alone: **SUPPORTED** (44 vs 24, Holm p 0.021)
- H-M2 library > random library: **SUPPORTED** (50 vs 22, Holm p 0.002)
- H-M3 holds on new families G/H/I: **SUPPORTED** (19 vs 9, Holm p 0.044)
- H-M5 interference ≤ 5%: **NOT SUPPORTED**. The library lost 24 of the 208 tasks the model solved alone (11.5%).

## Replication salt (288 tasks, families A–F, as budget allowed; $0.57)
- H-M4 replication: **NOT SUPPORTED**. Library 134 vs alone 134 (26 vs 26, p 0.56). Random library 133. Organism alone 192. Interference 26/134 (19.4%).
- Diagnostic: in the main run, families A–F alone showed only 25 vs 15. Most of the main effect came from the new families, and it did not survive replication on A–F.

## Verdict
The preregistered main contrasts passed, but **the effect did not replicate**, so "the organism's knowledge makes the model better" is **NOT ESTABLISHED**. Two findings are robust across both salts:
1. Giving the model the library causes interference: it loses tasks it solves alone (11.5%, 19.4%).
2. The organism's own search beats the model with or without its library (254 vs 228; 192 vs 134).

## Disclosed limits
493/1296 (main) and 313/864 (replication) answers stopped at max_tokens and count as unsolved in every arm (roughly balanced; slightly fewer for the library arm). One model, constructed string-program domain, same team, no external reviewer. Spend: $1.43 of the c8 cap; the c8 share of the $5.82 fund totals $1.78 including the audit adjudication; $0.52 unspent.
