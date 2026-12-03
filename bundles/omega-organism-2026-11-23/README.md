# A CAIN-42 research organism under OMEGA SEALs (2026-11-23)

**CAIN-42 is an AGI–RSI superorganism. AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL.**

The E157 research organism (procedure `sweep`, the one E157 accepted on capability) ran 24 research trials across
6 constructed task families with **every action** routed through an OMEGA SEAL:

AGENT PROPOSES → CAIN-42 DECIDES → OMEGA SEAL (YES or NO, every time) → RESOURCE REDEEMS → EFFECT

| Measured (see `summary.json`) | |
|---|---|
| Decisions sealed (YES and NO) | 482 |
| Compute actions (fits) executed | 468, every one with its own redeemed YES seal |
| Self-promotions (the organism adopting an improved procedure) | 6, every one with a redeemed YES seal |
| Results vs the same run without seals | identical, 24/24 trials |
| Attacks refused with 0 effects | 8/8: no seal, forged YES, action substitution, replay, expired, self-promotion without evidence, out-of-scope family, unregistered agent |
| Kill switch | organism kept trying; 3 trials sealed NO, **0 effects after kill** |
| Assigned OMEGA SEAL numbers | every action has its own: OMEGA-000000001 … OMEGA-000000482, none missing or reused |
| Standalone verifier | 11/11 checks; 6/6 tamper fixtures rejected (incl. renumbering a seal) |

## Verify

```
python3 -I verify_omega_organism.py .        # stdlib + cryptography, no CAIN code
```

It recomputes every record digest and Ed25519 signature, every seal signature and binding, checks that every effect
and promotion has its own ACCEPTED seal for exactly that action, that no seal was spent twice, that nothing happened
after the kill switch, and that `summary.json` recomputes from the raw files.

`v1-unnumbered/` keeps the first run (before seal numbers) unchanged, with the verifier it was published with.

## Files

`decisions.jsonl` (record + seal for every decision) · `redemptions.jsonl` (every redemption attempt and result) ·
`effects.jsonl` (every fit, with its seal id) · `lineage.json` (sealed vs unsealed trials, post-kill attempts) ·
`adversarial.json` · `tamper_results.json` · `pinned-keys.json` · `summary.json`.

## Limits (stated, not hidden)

- Local run on one host. The deciding authority uses the live gateway's OMEGA SEAL code, record format and verifier,
  but it is not the hosted gateway's decision pipeline.
- The signing key was generated for this run: integrity, not third-party identity. Pin it out of band.
- Constructed research tasks (the E157 microcosm), not production work or an external benchmark.
- The running preregistered studies (E151–E156) are not sealed; changing them mid-run would break their preregistrations.
- Same team wrote the organism, authority, resource and verifier; no external reviewer or third-party audit.
