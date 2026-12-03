# E151 Public Surface Audit — E150 publication parity

CAIN-42 · FIRME AI CORPORATION · **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

E150's publication audit reported cross-site parity. E151 re-checked every public surface independently with cache-busted requests (`?cb=<random>`), content hashes, and a headless-browser render. Raw record: `artifacts/e151/baseline/public_surface_audit.json`.

## What was checked (2026-11-22, after E150's release commit `e0a885ec7`)

| Check | cainstudio.online | mcpgate.online | clawx.click | Hugging Face Space |
|---|---|---|---|---|
| `/e150-snapshot.json` served (HTTP 200) | ✓ | ✓ | ✓ | links to cainstudio |
| E150 snapshot identical across sites (SHA-256 `ef5024d8…`) | ✓ | ✓ | ✓ | — |
| Snapshot cites Merkle `f990aef9…`, prereg `022afabb…`, `NOT_PROMOTED`, H1 `INCONCLUSIVE` | ✓ | ✓ | ✓ | — |
| E150 block present and the newest evolution block | ✓ | ✓ | ✓ | ✓ (first block) |
| E149 / E148 / E147 snapshots still served (history kept) | ✓ | ✓ | ✓ | ✓ (E149, E148 blocks) |
| AGI–RSI portal feed leads with E150 | **✗ → fixed** | **✗ → fixed** | **✗ → fixed** | — |
| RSI record includes E149 and E150 | **✗ → fixed** | **✗ → fixed** | **✗ → fixed** | **✗ → fixed** |

## Discrepancy found and resolved

The E150 content itself was correct on every surface. The discrepancy was in two **shared feeds rendered by JavaScript**, which the E150 audit did not cover:

1. **`/agi-rsi-portal.json`** (the AGI–RSI portal at the top of all three homepages) had no E150 entry; its rotating headline began with E148, so a visitor could read E148/E147-era material as the latest result.
2. **`/rsi-record.json`** (the RSI record table on llms.txt, the AGI evidence index, labs, the RSI research lab and the Hugging Face Space) ended at E148.

Both generators were extended to read E149 and E150 from their published snapshots (`scripts/cain42_site/build_agi_rsi_portal.py`, `scripts/evolution147/publish_rsi_record.py`) and republished, including to the Hugging Face Space (commit `cb950af3`). Re-fetch confirmed: portal milestones now begin `E150, E148, E147` on all three sites; the RSI record ends `E148, E149, E150` on all three sites and on the Space. The E150 row states the result as efficiency, not more discoveries.

## Placement note

The AGI–RSI portal is the first block after `<body>` on the three homepages (an owner directive). The portal's headline now begins with the E150 result, so E150 is what the first screen shows; the E150 detail block follows immediately below. `llms.txt` differs between clawx.click and the other two sites only by intended site-specific lines (the deep company record on clawx.click).

## Still to do at E151 publication

Every check above is repeated after E151 is sealed, plus: E151 shown as the current evolution, E148–E150 visible in the timeline with their verdicts, and live evidence links resolving (G24).
