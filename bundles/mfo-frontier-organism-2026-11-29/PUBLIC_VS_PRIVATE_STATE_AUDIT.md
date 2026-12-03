# Public vs. Private State Audit

**Generated:** 2026-11-29T02:04:19Z  
**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL

## 1. Live Surface Verification

| Surface | Reachability / HTTP | Mandatory Status Line | Notes |
|---|---|---|---|
| `https://cainstudio.online/` | HTTP 200 (reachable=True) | status_line=True | OK |
| `https://mcpgate.online/` | HTTP 200 (reachable=True) | status_line=True | OK |
| `https://clawx.click/` | HTTP 200 (reachable=True) | status_line=True | OK |
| `https://audit.cainstudio.online/` | HTTP None (reachable=False) | status_line=False | <urlopen error [Errno -2] Name or service not known> |
| `https://cainstudio.online/rsi-claims.json` | HTTP 200 (reachable=True) | status_line=True | OK |
| `https://clawx.click/rsi-record.json` | HTTP 200 (reachable=True) | status_line=True | OK |
| `https://clawx.click/omega-validation.json` | HTTP 200 (reachable=True) | status_line=True | OK |
| `https://clawx.click/ccm-snapshot.json` | HTTP 200 (reachable=True) | status_line=True | OK |
| `https://cainstudio.online/ccm-snapshot.json` | HTTP 200 (reachable=True) | status_line=True | OK |
| `integrations/huggingface-space/` (local mirror) | exists=True | status_line=True | Local mirror inspected; remote HF push not modified by this audit. |

## 2. Canonical Claims vs. Local Bundles & Seals

- **Claims audited:** 398 (`clawx-site/rsi-claims.json`)
- **Missing evidence bundle directories:** 0
- **Missing referenced OMEGA seals:** 0
- **Future-dated or impossible timestamps in seals:** 0
- **Malformed seal files:** 0

## 3. Concrete Discrepancies Detected (Preserved Honestly)

1. **OMEGA Seal Index Drift (`DEFECT-SEAL-INDEX-DRIFT`):** Both `clawx-site/evidence/omega-publication-seals/INDEX.json` and `seals/*.json` report 460 entries, but **8 seal numbers in `seals/*.json` are missing from `INDEX.json`** (`[353, 355, 356, 358, 360, 361, 659, 800]`) and **8 seal numbers in `INDEX.json` have no corresponding file in `seals/`** (`[70, 71, 72, 73, 74, 75, 76, 658]`). Per-seal signed JSON files remain authoritative.
2. **Audit Subdomain DNS (`DEFECT-AUDIT-SUBDOMAIN-DNS`):** `https://audit.cainstudio.online/` fails DNS resolution (`Name or service not known`).
3. **Private vs. Public Research Lag:** Peer studies `CLR`, `GTX`, and `FRJ` completed on 2026-11-29 in local `artifacts/` and are not yet published/sealed on public homepages; `MSR` is actively running. Our Maximum Frontier Organism mission writes exclusively to `research/maximum_frontier_organism/` and `cain/maximum_frontier_organism/` without mutating shared public pages concurrently.
