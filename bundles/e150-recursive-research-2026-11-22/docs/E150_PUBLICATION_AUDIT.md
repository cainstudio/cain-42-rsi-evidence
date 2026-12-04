# E150 Publication Audit (G21)

CAIN-42 · FIRME AI CORPORATION · **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL** · checked 2026-11-22 ~22:30Z

## Cross-site parity (cache-busted)

| Surface | `e150-snapshot.json` | Bundle `MANIFEST.json` | E150 block first after `<body>` |
|---|---|---|---|
| cainstudio.online | MATCH (`ef5024d8…`) | MATCH (`8c878394…`) | yes |
| mcpgate.online | MATCH | MATCH | yes |
| clawx.click | MATCH | MATCH | yes |
| Hugging Face Space | read cross-origin from cainstudio.online | same | yes |

Bundle Merkle root `f990aef92e47c18589607bf245b075c3e107ac2c42eda51de947d86268a65848`; offline verifier 24/24; 7/7 tamper fixtures rejected.

## Live in-browser verification (headless Chromium, production)

All checks pass on cainstudio.online, mcpgate.online, clawx.click and the Space: signed manifest, Merkle root,
preregistration hash, prereg → chains → freeze → salt order, chains = freeze record, genome hashes and lineage
(C1= C2= C3= D1✓ D2✓ D3= B1= B2= B3✓), salt commitment, run signature, 1,760/1,760 confirmatory and 96/96 replication
signatures, budget caps, H1, Holm family, replication and promotion recomputed and equal to the published values.

Signature-check time: 0.3–1.7 s on cainstudio.online, mcpgate.online and the Space; ~19 s on clawx.click. Signature
checks now run in a same-origin Web Worker (ClawX's CSP blocks `blob:` workers) and decorative animation pauses while a
verifier runs; ClawX remains slower in the headless test, most likely because its many animated blocks saturate the
test browser's CPU. Results are correct there; the speed gap is a known limitation.

## G21

**PASS** by its preregistered criterion (byte-identical snapshot on the three domains). The sealed `gates.json` records
G21 as `PENDING` because the live check happens after sealing; this audit resolves it. Promotion stays NOT_PROMOTED.
E145–E149 bundles unchanged.
