# CII — limitations (published unchanged)

- **Record-level, not a re-execution of the science.** The 16 core bundles are re-certified by
  their *own* auditors from clean copies; the studies' measurements are not recomputed here.
- **Mapping is a frozen human claim.** The study→capability assignments in
  `CAPABILITY_MAP.json` (sha256 `a7dfe337020e4ad9591d80b52a65c4fa9266bc1f70c93a1bf1a50c21f24ea289`) are assertions about what each study
  measured. The registry derives state from evidence tier, but the *taxonomy binding* is curated
  and could be contested. The file is part of the record so a reviewer can contest it.
- **Coverage is a floor, not a ceiling.** A pair counts as tested only when a SUPPORTED study
  declares a composition arm and lists both capabilities. Studies whose snapshots predate the
  normalized verdict schema appear as `VERDICT_UNPARSED` and are never credited.
- **112 canonical rows have no local bundle** (published
  seal/snapshot only) and **106 have no published snapshot**. Those are
  indexed from whatever exists and flagged; they are not counted as verified capabilities.
- **The seal index is a cache written by concurrent publishers.** Entries can be absent, renumbered
  by a later writer, or lack a number (6 bundle seal files carry none). The audit preserves and
  reports these; it does not repair the signed record.
- **cainstudio.online and mcpgate.online share one document root**, so "three surfaces" is one root
  served under two names plus clawx; the Hugging Face Space is a static mirror and is
  19 snapshots behind.
- **No external reviewer.** Every promoted result still reads NOT_OBTAINED; this index cannot
  change that. A packet exists (RVP) but no review has been received.
- **No second-order compounding was found** in the mapped corpus. That is the result, not a gap in
  the audit; it is the answer to Part XIV at corpus scale.
- **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL.**
