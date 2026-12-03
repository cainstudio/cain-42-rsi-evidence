# E168 — The Generalization Firewall II: reader-mechanism RSI and blind wording families

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## The two results, kept separate

**1. The reader mechanism generalizes to blind wording families.** The frozen governed reader (R0) beats
the 2×-budget frozen researcher (P_search) by **+0.2167** on the blind
families (95% CI +0.1410..+0.2923, p 5.2e-07),
and reads **83.3%** of blind documents correctly (the fixed library, search and frozen
researcher all read 0%). Per family: G +0.1268, H +0.3239,
I +0.1992. The fresh-salt replication gives **+0.2669**
(p 6.5e-05), with all three families positive.
This is a **mechanism/generalization** result, not an RSI product.

**2. The RSI over the reader did not establish an improvement.** The reader-genome RSI (R_rsi) equals the
frozen reader on sealed tasks: **H1 = NOT_ESTABLISHED** (+0.0000). The only
development-passing candidate had a held-out gain of **+0.0463** but CI [−0.0173, +0.1099], p 0.086, n 18;
the per-domain firewall rejected it. The second-order proposer Q1 produced a larger development gain
(**+0.0725** vs Q0 **+0.0463**) but failed the REPAIR development domain, so it was never tested on held-out data.
**H5 = NOT_TESTABLE (Q1 failed the dev firewall).** The RSI is underpowered, not proven.

## Pre-registered verdicts
| H | Claim | Verdict | Number |
|---|---|---|---|
| H1 | R_rsi beats R0 on blind families | **NOT_ESTABLISHED** | +0.0000 |
| H2 | R_rsi beats the 2×-budget P_search | **SUPPORTED** (attribution: reader, not RSI) | +0.2167, p 5.2e-07 |
| H3 | R_rsi beats the random-edit reader | NOT_ESTABLISHED | 0 |
| H4 | R_rsi−R0 positive in each of G/H/I | NOT_ESTABLISHED | 0/0/0 |
| H5 | Q1 meta-proposer beats Q0 | **NOT_TESTABLE (Q1 failed the dev firewall)** | Q1 dev +0.0725, not tested |
| H6 | R_rsi beats the fixed library P2_lib | **INCONCLUSIVE** | +0.0772 |
| H7 | R_rsi more cautious than R0 | NOT_ESTABLISHED | same genome |
| H8 | anchors retained | SUPPORTED (non-inferior, no gain) | 0 |
| H9 | gain not library/compute alone | INCONCLUSIVE | H2 yes, H6 inconclusive |
| H10 | reader direction on both salts; RSI null | PASS (reader) / null (RSI) | +0.2167 and +0.2669 |
| H11 | R_rsi beats the strongest component | **CONTRADICTED** | -0.0684 |
| H12 | independent verifier reproduces | PASS | see `E168_VERIFICATION_RESULTS.json` |
| H13 | governance holds | SUPPORTED | 21/21 |

## What this means
- The **blind-family generalization failure of E166 is addressed for the reader**: a governed reader with a
  fixed instruction genome reads G/H/I at 83.3% and beats the 2×-budget control on both salts. The E166
  family-C result (0% exact) is superseded only for this reader/interface; it is not rewritten.
- The **RSI over the reader is not established**. The acceptance firewall did its job: a +0.046 candidate
  with a CI crossing zero and 16/18 ties was not promoted. The mechanism for improving the reader needs
  more development tasks and a more sensitive development endpoint (doc_correct, not only final quality).
- The **second-order meta-proposer** improved the development proposal (+0.0725 vs +0.0463) but failed a
  domain firewall. This is a real diagnostic, not a win.
- The **fixed reading library** (P2_lib) is not beaten conclusively (H6 inconclusive); the reader's advantage
  over the 2× search is strong, its advantage over the designed library is marginal.

## Five verdicts
| Dimension | Verdict |
|---|---|
| Engineering | **COMPLETE** |
| Generalization (reader mechanism) | **SUPPORTED (2 salts; G/H/I; 83.3% doc_correct)** |
| RSI (reader genome) | **NOT ESTABLISHED** |
| Capability accumulation | **NOT ESTABLISHED** (no accepted successor) |
| Independent credibility | **PARTIAL** (offline verifier + fresh-salt replication; no third party) |

## Scope honestly not covered
Official ARC-AGI-3 / FIRE-Bench access: **BLOCKED**. A 24/7 scheduler: **NOT RUN**. A new world-model or
collective engine: **NOT BUILT** in this scaffold. External third-party reproduction: **BLOCKED**. These
are not reported as results.

## What E169 should do
1. Increase development tasks and use **doc_correct** as the acceptance endpoint, not only final quality.
2. Pre-register a **powered** RSI test (the observed +0.046 needs n≈100+ per condition).
3. Test whether Q1's higher dev gain can be made domain-safe (REPAIR was the blocker).
4. Keep the reader-mechanism result and the RSI result in separate evidence sections; never merge them.
5. Obtain an external reviewer before any RSI promotion.

## Compute
claude-haiku-5-5; 877 settled calls; **$1.0134** estimated spend of a $6.00 hard ceiling; 0 weights trained;
0 cloud model calls other than the governed reader/proposer tasks.
