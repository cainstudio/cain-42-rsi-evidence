# RSI-KIT-2

Eight sealed RSI evidence bundles re-verified from clean copies: RSD-1, SIA-1, SIA-2, SIA-3, SIA-4, SIA-7C, SIA-8C, SIA-9C.

One command: `python3 verify_rsi_kit2.py --repo <root>` (stdlib only). For each bundle it copies it to a fresh temporary directory, runs that bundle's own standalone verifier with `python3 -I`, checks the seal is ALLOWED and its Merkle root matches, and prints a typed PASS/FAIL.

Result: **8/8 PASS**.

This is record-level reproduction by the same team. It is **not** an independent external review; the studies are constructed microcosms; the engine source is withheld from each public bundle.

AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL
