# E179 — Does CAIN-42's self-improvement compound over several generations?

FIRME AI CORPORATION · CAIN-42 · **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict: COMPOUNDING_NOT_ESTABLISHED.** Consecutive generations that beat their own parent on sealed campaigns: main 2, replications 2 / 2 / 2.

## Chain main
- generation 1: added ['lexicon', 'neg_scope', 'provenance', 'retraction', 'shrink', 'uncertainty'] → researcher ['lexicon', 'neg_scope', 'provenance', 'retraction', 'shrink', 'uncertainty']; child − parent +0.0803 (95% CI +0.0687..+0.0919, p=5.2e-37, n=576) → **SUPPORTED**
- generation 2: added ['halving'] → researcher ['halving', 'lexicon', 'neg_scope', 'provenance', 'retraction', 'shrink', 'uncertainty']; child − parent +0.1776 (95% CI +0.1578..+0.1973, p=3.8e-56, n=576) → **SUPPORTED**
- generation 3: stopped — no development episode found an improvement on top of the parent

## Chain rep1
- generation 1: added ['lexicon', 'neg_scope', 'provenance', 'retraction', 'shrink', 'uncertainty'] → researcher ['lexicon', 'neg_scope', 'provenance', 'retraction', 'shrink', 'uncertainty']; child − parent +0.0747 (95% CI +0.0632..+0.0862, p=4.6e-33, n=576) → **SUPPORTED**
- generation 2: added ['halving'] → researcher ['halving', 'lexicon', 'neg_scope', 'provenance', 'retraction', 'shrink', 'uncertainty']; child − parent +0.1680 (95% CI +0.1500..+0.1861, p=2.6e-59, n=576) → **SUPPORTED**
- generation 3: stopped — no development episode found an improvement on top of the parent

## Chain rep2
- generation 1: added ['lexicon', 'neg_scope', 'provenance', 'retraction', 'shrink', 'uncertainty'] → researcher ['lexicon', 'neg_scope', 'provenance', 'retraction', 'shrink', 'uncertainty']; child − parent +0.0920 (95% CI +0.0807..+0.1033, p=3e-48, n=576) → **SUPPORTED**
- generation 2: added ['halving'] → researcher ['halving', 'lexicon', 'neg_scope', 'provenance', 'retraction', 'shrink', 'uncertainty']; child − parent +0.1765 (95% CI +0.1583..+0.1948, p=6.6e-63, n=576) → **SUPPORTED**
- generation 3: stopped — no development episode found an improvement on top of the parent

## Chain rep3
- generation 1: added ['lexicon', 'neg_scope', 'provenance', 'retraction', 'shrink', 'uncertainty'] → researcher ['lexicon', 'neg_scope', 'provenance', 'retraction', 'shrink', 'uncertainty']; child − parent +0.0787 (95% CI +0.0681..+0.0893, p=2.2e-41, n=576) → **SUPPORTED**
- generation 2: added ['halving'] → researcher ['halving', 'lexicon', 'neg_scope', 'provenance', 'retraction', 'shrink', 'uncertainty']; child − parent +0.1967 (95% CI +0.1786..+0.2149, p=1.3e-74, n=576) → **SUPPORTED**
- generation 3: stopped — no development episode found an improvement on top of the parent

## Why generation 2 gained more than generation 1 (exploratory, not preregistered; 8 fresh campaigns)

- `halving` alone on the base researcher: +0.158; on top of generation 1: +0.183 (synergy +0.024).
- Generation 1's six patches: +0.081, almost exactly the sum of their individual gains (+0.081): additive, no interaction.
- So the largest improvement was available from the start; generation 1 missed it because its diagnosis step only flags patches that match observed reading errors, and `halving` changes how the experiment budget is spent. Generation 2 recovered it by trying every remaining patch. The compounding is mostly a search-order effect plus a small genuine synergy, not a new capability.
- `halving` is successive halving, a known algorithm (Jamieson & Talwalkar 2016); nothing here is novel.

## Limits

- Constructed research substrate; the improvement library is finite (8 designed patches), so compounding must saturate; duration alone cannot extend it.
- The organism selects and combines designed patches using the improvement process it chose for itself (E172); it does not write new patches.
- $0, no model calls; same team; no external review.
