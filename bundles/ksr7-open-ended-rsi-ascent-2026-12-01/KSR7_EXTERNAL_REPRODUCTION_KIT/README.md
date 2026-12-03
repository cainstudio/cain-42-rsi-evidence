# KSR-7 external reproduction kit

Status: **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED** · external reproduction **EXTERNAL_REPRODUCTION_PENDING** · 0 outside attestations.

## What this kit is

A record-level reproduction package for the KSR-7 campaign. It verifies the sealed bundle from a clean copy
and re-derives every reported number from the sealed rows with a stdlib-only verifier that imports no CAIN code.

## Run it

```bash
python3 verify_reproduce.py /path/to/bundle
```

Expected: `KSR-7 offline verifier: N/N checks passed` and `VERDICT OK`.

## What it proves

- the manifest signature, the file hashes and the Merkle root;
- the three salt commitments against the revealed salts;
- every paired contrast, Holm correction, MDE, hypothesis verdict and the corrected governance reading;
- that the negative results (gates B, C, D, E, G, K) were preserved.

## What it does not prove

- It does **not** re-execute the KSR-7 engine. The engine source is withheld under the IP rule; its SHA-256 is
  recorded in `MANIFEST.json`, and a named external reviewer receives the source under an agreement.
- It is **not** an external review. Same team, same host. A signed attestation from an outside reviewer is
  required before this status can change.

## Attestation

Sign `ATTESTATION_TEMPLATE.json` with an Ed25519 key, publish your public key out of band, and send both. CAIN-42
publishes the attestation unedited beside the bundle, PASS or FAIL.
