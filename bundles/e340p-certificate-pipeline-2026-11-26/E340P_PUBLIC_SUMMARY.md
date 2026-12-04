# E340-P — The Certificate Pipeline, End to End

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL** · **Verdict: END_TO_END_PIPELINE_EXACT**

Run the pipeline: identify, verify the certificate, then buy. On **96** cells the unverified
pipeline retained **32** wrong families — **100%** of
captured claims. Verify-then-buy retained **0** wrong families, refused
**0%** of **64** correct anchors, and kept a
family for **64/64** true rules at the E334 one-lie denial
of **25.0%**. Buying first and auditing after reaches the same zero wrong families but
costs **2189** more labels. Partial checks retain wrong families (five-row
**8**, half **2**). The pipeline is self-funding:
**+491** labels versus buying unverified.

0 model calls, $0 API, one host. Limits: constructed worlds; modelled oracles; greedy certificates;
label counts are a design cost; external reviewer NOT OBTAINED.
