# Level-E reviewer packet (one hour)

You do not need CAIN, our packages or our servers. Python 3 and the `cryptography` package are
enough; each bundle's own standalone verifier imports no CAIN code.

1. `python3 verify_all_offline.py .` — copies each bundle to a fresh temporary directory, runs its own
   verifier with `python3 -I`, and checks the seal index (ALLOWED) and the Merkle root.
   Expected: `all_ok: true`, three bundles.
2. Read `LEVEL_E_CLAIMS.md`. Each claim names the exact numbers to recompute and the falsifier.
3. If you agree or disagree, fill `ATTESTATION_TEMPLATE.json`, sign the canonical JSON with your
   Ed25519 key, and send it with your public key. We publish it unedited beside the bundles.

What this proves: the records have not changed since sealing and the published rows reproduce the
published numbers. What it does not prove: that the claims are the best interpretation, that the
engine (withheld) is correct, or that the constructed world generalises. Say so if you think so.

Costs: 0 model calls, $0. Time: about 10-60 minutes depending on how much you recompute.
