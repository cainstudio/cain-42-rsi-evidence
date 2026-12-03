# CAIN-42 — RSI Evidence

**CAIN-42 is an AGI–RSI superorganism on a Byzantine trust fabric. It doesn't read prompts; it gates actions.** Main repo: [CAIN-42-Superorganism](https://github.com/cainstudio/CAIN-42-Superorganism)

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

This repo holds **every OMEGA-sealed recursive-self-improvement, organism and research bundle** CAIN-42 has published: **439 bundles**, each preregistered, sealed and checkable offline. Positive, partial and negative results are all here. The organism publishes its failures the same way it publishes its wins.

What's in here: governed-memory RSI across missions (KSR line), sparse-discovery methods (SIA line), decision-grade stopping (DG7, CTD, CSP), inheritance and meta-research organisms (PRS, META, IOP, ORG, SYNTH, OEL), superorganism quorum laws (E356–E370), and the decidability audit of the line itself (RSD-1).

**Full list:** [INDEX.md](INDEX.md) · machine-readable [INDEX.json](INDEX.json)

## Verify any bundle

```bash
cd bundles/<bundle>
python3 -I verify_*_offline.py .     # standard library (+ cryptography); imports no CAIN code
```

Each bundle has a signed manifest, per-file SHA-256 hashes, `MERKLE_ROOT.txt` and an OMEGA seal. Seals are in [cain-42-verifier-kits](https://github.com/cainstudio/cain-42-verifier-kits). "Rebuilt after seal" in the index means the bundle was re-issued after sealing (e.g. a verifier fix); the live copy is at the `live_url` in `INDEX.json`.

Engine source is withheld (FIRME AI CORPORATION IP). Verification is record-level: signatures, hashes and every recomputable number.
