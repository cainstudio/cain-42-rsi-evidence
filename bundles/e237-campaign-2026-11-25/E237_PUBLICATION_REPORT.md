# E237 — Publication report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Two bundles, one campaign

| Bundle | Contents | Seal |
|---|---|---|
| `e237-persistent-organism-2026-11-25` | preregistration, salts, run report, episodes/witnesses, governance receipts, completion, acceptance registry, final report, verifier | **OMEGA-000000170 ALLOWED** |
| `e237-campaign-2026-11-25` | executive summary, forensic baseline, bibliography, architecture, roadmap, G01–G20 registry, experimental results, knowledge/transfer/continual/RSI/governance reports, failures, replication, this report, adversarial lab, campaign verifier | sealed after signing; the post-seal `PUBLICATION.json` records the number |

The core result is **not rewritten** by the campaign layer. The campaign bundle cites the core bundle's Merkle root and seal; it does not replace them.

## Canonical locations

- Core: `https://clawx.click/evidence/e237-persistent-organism-2026-11-25/`
- Campaign: `https://clawx.click/evidence/e237-campaign-2026-11-25/`
- Mirrors: `https://cainstudio.online/proof/bundle/<name>/`, `https://mcpgate.online/e237.html`, Hugging Face Space.
- Claim ledger: `C-E237` in `/rsi-claims.json`.
- History: one append-only chapter (`E237 · persistent governed organism`).

## Ordering disclosure

The campaign bundle is signed and sealed **before** the public surfaces are synchronized, so its G19 status is **PARTIAL** at seal time. The post-seal `PUBLICATION.json` (allowed as an unlisted extra by the verifier, as in E235) is the completion record. This is disclosed rather than hidden.

## What is published

- The measured result and its limits.
- The G01–G20 acceptance registry with **6 PASS / 13 PARTIAL / 1 BLOCKED / 0 FAIL**.
- The adversarial lab with its NOT_IMPLEMENTED finding (permit revocation).
- The negative exploratory carry-over result.
- The frontier bibliography with the explicit statement that CAIN does not reproduce those systems.

## What is not published

- Engine source, salts before the run, permit key, emergency key, SQLite stores.
- Any claim that the system is AGI, that RSI is more than experimental, that it may act without limits, that it is ready for production, or that it has an external audit, SOC 2 or certification.

## Post-seal record

`PUBLICATION.json` in each bundle records: the seal label and verdict, the Merkle root, the four surface URLs, the verifier and tamper counts, the HF push status, and the limits.
