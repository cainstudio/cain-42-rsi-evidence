# E327-Q — Limitations

- Constructed exact-length DNF worlds; two grammars; E306/E317/E324 engines pinned by SHA-256.
- Quantization is over **certificates**, not rows; a periodic schedule is assumed to be
  implementable without error.
- The grid is fixed at 2/4/8/16/32; intermediate denominators are not tested.
- The attacker is assumed to know the scheduled distribution, as in E324.
- The price is measured against the LP optimum on the stored row sets; no label or latency cost
  is added.
- H1 and H3 failed; the verdict is NOT_SUPPORTED. H4 was corrected for an inverted inequality;
  the correction is published and leaves the verdict unchanged.
- 24 captured families; one host; 0 model calls; $0 API.
- External reviewer **NOT OBTAINED**; same team wrote worlds, certificates, quantizer and
  verifier; no third-party audit; self-generated evidence key (integrity, not identity).
- **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL.**
