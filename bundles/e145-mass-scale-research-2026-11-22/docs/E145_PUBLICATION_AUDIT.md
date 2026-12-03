# E145 Publication Audit

CAIN-42 · FIRME AI CORPORATION · Evolution 145 · **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

| Check | Result | Detail |
|---|---|---|
| e144_verifier | PASS | 12/12 checks passed; 0 failed |
| verifier | PASS | 17/17 checks passed |
| clean_verifier | PASS | 17/17 checks passed |
| sites_agree | PASS | {"https://cainstudio.online": [40, "ff824be1a4303dadbd1e3c61d15f50235128d1548a989257f99983dcb6931a4a"], "https://clawx.click": [40, "ff824be1a4303dadbd1e3c61d15f50235128d1548a989257f99983dcb6931a4a"], "https://mcpgate.online": [40, "ff824be1a4303dadbd1e3c61d15f50235128d1548a989257f99983dcb6931a4a"]} |
| live_snapshot | PASS | live seq (40, 'ff824be1a4303dadbd1e3c61d15f50235128d1548a989257f99983dcb6931a4a'), local seq 40 |
| site_cainstudio | PASS | 1516869 bytes |
| site_clawx | PASS | 521246 bytes |
| site_mcpgate | PASS | 585667 bytes |
| hf | PASS | index block + e145.html |
| bundle_clawx | PASS | public MANIFEST.json equals local |
| bundle_studio | PASS | public MANIFEST.json equals local |
| _checked_at | PASS | 2026-11-22T15:53:10Z |

All three homepages carry one `CAIN-E145-LIVE` block that renders `/e145-snapshot.json`; cainstudio.online and mcpgate.online are served from the same directory and clawx.click receives a byte-identical copy every two minutes. The block holds no numbers of its own. Each visitor sees one of 30 spotlights (first-party localStorage counter, no fingerprinting); a spotlight changes which part of the evidence is foregrounded, never a number.
