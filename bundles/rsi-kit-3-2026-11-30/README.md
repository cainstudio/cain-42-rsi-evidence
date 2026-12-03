# RSI-KIT-3 — four newest CSP/PPS records

One command re-verifies CSP-1, CSP-2, CSP-3 and PPS-1 from clean copies:

```
python3 verify_rsi_kit3.py <this directory>
```

Each bundle's own verifier is run with `python3 -I`; the seal must be ALLOWED and the Merkle root must match.
This is record-level reproduction by the same team, **not** an external review. 0 external attestations.
